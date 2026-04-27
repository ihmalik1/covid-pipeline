import pandas as pd
import os
import io
import time
from sqlalchemy import create_engine, text
from sqlalchemy.exc import InternalError, OperationalError

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

engine = create_engine(
    "postgresql://postgres:1122@localhost:5432/covid_db",
    pool_size=10,
    max_overflow=20
)


# ----------------------------
# COPY HELPER (FIXED COLUMN MAPPING)
# ----------------------------
def copy_to_postgres(conn, df, table_name):
    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)

    # Get column names from the dataframe to tell Postgres where they go
    columns = ", ".join(df.columns)
    
    raw_conn = conn.connection
    cursor = raw_conn.cursor()

    # Explicitly specify columns to skip the 'id' serial column
    cursor.copy_expert(
        f"COPY {table_name} ({columns}) FROM STDIN WITH CSV",
        buffer
    )


# ----------------------------
# MAIN LOAD FUNCTION (WITH RETRY LOGIC)
# ----------------------------
def run(report_date_raw: str, retries=3):

    dim_path = os.path.join(PROCESSED_DIR, f"dim_{report_date_raw}.csv")
    fact_path = os.path.join(PROCESSED_DIR, f"fact_{report_date_raw}.csv")

    if not os.path.exists(fact_path):
        print(f"Missing file: {report_date_raw}")
        return

    dim_df = pd.read_csv(dim_path)
    fact_df = pd.read_csv(fact_path)

    # rename keys
    dim_df.rename(columns={"combined_key": "location_id"}, inplace=True)
    fact_df.rename(columns={"combined_key": "location_id"}, inplace=True)

    # ----------------------------
    # CLEANING
    # ----------------------------
    text_cols = ["admin2", "province_state", "fips", "location_id"]

    for col in text_cols:
        if col in dim_df.columns:
            dim_df[col] = dim_df[col].fillna("").astype(str)

        if col in fact_df.columns:
            fact_df[col] = fact_df[col].fillna("").astype(str)

    # Integer columns: Force to int to remove ".0" decimals
    int_cols = ["confirmed", "deaths", "recovered", "active"]
    for col in int_cols:
        if col in fact_df.columns:
            fact_df[col] = pd.to_numeric(fact_df[col], errors="coerce").fillna(0).astype(int)

    # Float columns: Ensure they are numeric
    float_cols = ["incident_rate", "case_fatality_ratio"]
    for col in float_cols:
        if col in fact_df.columns:
            fact_df[col] = pd.to_numeric(fact_df[col], errors="coerce").fillna(0)

    # ----------------------------
    # REPORT DATE
    # ----------------------------
    report_date_str = pd.to_datetime(
        report_date_raw,
        format="%m-%d-%Y"
    ).strftime("%Y-%m-%d")
    
    fact_df["report_date"] = report_date_str

    # ----------------------------
    # DB LOAD (WITH DEADLOCK PROTECTION)
    # ----------------------------
    attempt = 0
    while attempt < retries:
        try:
            with engine.begin() as conn:

                # 1. SKIP if already loaded
                exists = conn.execute(
                    text("SELECT 1 FROM fact_covid WHERE report_date = :d LIMIT 1"),
                    {"d": report_date_str}
                ).fetchone()

                if exists:
                    print(f"Already loaded: {report_date_raw}")
                    return

                # 2. DIM (UPSERT VIA TEMP TABLE)
                temp_table = f"temp_dim_{report_date_raw.replace('-', '_')}"
                conn.execute(text(f"DROP TABLE IF EXISTS {temp_table}"))
                conn.execute(text(f"CREATE TEMP TABLE {temp_table} (LIKE dim_location)"))
                copy_to_postgres(conn, dim_df, temp_table)

                conn.execute(text(f"""
                    INSERT INTO dim_location (location_id, country_region, province_state, admin2, fips, lat, long_)
                    SELECT location_id, country_region, province_state, admin2, fips, lat, long_ FROM {temp_table}
                    ON CONFLICT (location_id)
                    DO UPDATE SET
                        country_region = EXCLUDED.country_region,
                        province_state = EXCLUDED.province_state,
                        admin2 = EXCLUDED.admin2,
                        fips = EXCLUDED.fips,
                        lat = EXCLUDED.lat,
                        long_ = EXCLUDED.long_;
                """))
                conn.execute(text(f"DROP TABLE IF EXISTS {temp_table}"))

                # 3. FACT (DIRECT COPY)
                copy_to_postgres(conn, fact_df, "fact_covid")

            print(f"Loaded: {report_date_raw}")
            break # Success!
            
        except (OperationalError, InternalError) as e:
            if "deadlock detected" in str(e).lower():
                attempt += 1
                time.sleep(0.2 * attempt) # Wait and retry
                if attempt == retries:
                    print(f"[LOAD FAILED] {report_date_raw} -> Deadlock max retries reached")
            else:
                print(f"[LOAD FAILED] {report_date_raw} -> {e}")
                break
        except Exception as e:
            print(f"[LOAD FAILED] {report_date_raw} -> {e}")
            break