import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

os.makedirs(PROCESSED_DIR, exist_ok=True)


def run(report_date_raw):

    raw_file = f"{report_date_raw}.csv"
    raw_path = os.path.join(BASE_DIR, "data", "raw", raw_file)

    df = pd.read_csv(raw_path, dtype={"FIPS": "string"})

    # ----------------------------
    # CLEAN COLUMN NAMES
    # ----------------------------

    # 1. Normalize strings
    df.columns = (
        df.columns.str.strip()
        .str.lower()
    )

    # 2. Map headers to standard names
    rename_map = {
        "province/state": "province_state",
        "country/region": "country_region",
        "last update": "last_update",
        "long": "long_",
        "longitude": "long_",
        "latitude": "lat"
    }

    df.rename(columns=rename_map, inplace=True)

    # 3. Final normalization for spaces/dots
    df.columns = (
        df.columns
        .str.replace(" ", "_")
        .str.replace("/", "_")
    )

    # ----------------------------
    # GENERATE MISSING KEYS
    # ----------------------------

    if "combined_key" not in df.columns:
        province = df["province_state"].fillna("")
        country = df["country_region"].fillna("")

        df["combined_key"] = (
            province + ", " + country
        ).str.strip(", ")

    # ----------------------------
    # TEXT COLUMNS SAFETY
    # ----------------------------

    expected_text_cols = [
        "admin2",
        "province_state",
        "fips",
        "combined_key"
    ]

    for col in expected_text_cols:
        if col not in df.columns:
            df[col] = ""

    df[expected_text_cols] = df[expected_text_cols].fillna("")

    # ----------------------------
    # NUMERIC COLUMNS
    # ----------------------------

    numeric_cols = [
        "confirmed",
        "deaths",
        "recovered",
        "active",
        "incident_rate",
        "case_fatality_ratio"
    ]

    for col in numeric_cols:
        if col not in df.columns:
            df[col] = 0

    df[numeric_cols] = df[numeric_cols].fillna(0)

    # ----------------------------
    # DATE HANDLING
    # ----------------------------

    if "last_update" in df.columns:
        df["last_update"] = pd.to_datetime(
            df["last_update"],
            errors="coerce",
            format="mixed"
        ).dt.strftime("%Y-%m-%d")
    else:
        df["last_update"] = None

    report_date = pd.to_datetime(
        report_date_raw,
        format="%m-%d-%Y"
    ).strftime("%Y-%m-%d")

    # ----------------------------
    # DIM TABLE
    # ----------------------------

    dim_cols = [
        "combined_key",
        "country_region",
        "province_state",
        "admin2",
        "fips",
        "lat",
        "long_"
    ]

    for col in dim_cols:
        if col not in df.columns:
            df[col] = None

    dim_df = df[dim_cols].drop_duplicates().copy()

    # ----------------------------
    # FACT TABLE
    # ----------------------------

    fact_cols = [
        "combined_key",
        "confirmed",
        "deaths",
        "recovered",
        "active",
        "incident_rate",
        "case_fatality_ratio",
        "last_update"
    ]

    for col in fact_cols:
        if col not in df.columns:
            df[col] = None

    fact_df = df[fact_cols].copy()
    fact_df["report_date"] = report_date

    # ----------------------------
    # FILE OUTPUT
    # ----------------------------

    dim_file = os.path.join(PROCESSED_DIR, f"dim_{report_date_raw}.csv")
    fact_file = os.path.join(PROCESSED_DIR, f"fact_{report_date_raw}.csv")

    dim_df.to_csv(dim_file, index=False)
    fact_df.to_csv(fact_file, index=False)

    print(f"Saved: {fact_file}")

    return dim_df, fact_df