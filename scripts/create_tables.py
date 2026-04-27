from sqlalchemy import create_engine, text

# ----------------------------
# DATABASE CONNECTION
# ----------------------------
engine = create_engine(
    "postgresql://postgres:1122@localhost:5432/covid_db"
)

# ----------------------------
# DIMENSION TABLE
# ----------------------------
create_dim_table = """
CREATE TABLE IF NOT EXISTS dim_location (
    location_id TEXT PRIMARY KEY,
    country_region TEXT,
    province_state TEXT,
    admin2 TEXT,
    fips TEXT,
    lat FLOAT,
    long_ FLOAT
);
"""

# ----------------------------
# FACT TABLE
# ----------------------------
create_fact_table = """
CREATE TABLE IF NOT EXISTS fact_covid (
    id SERIAL PRIMARY KEY,
    location_id TEXT,
    confirmed INT,
    deaths INT,
    recovered INT,
    active INT,
    incident_rate FLOAT,
    case_fatality_ratio FLOAT,
    last_update DATE,
    report_date DATE,
    
    FOREIGN KEY (location_id)
        REFERENCES dim_location(location_id)
);
"""

# ----------------------------
# EXECUTION
# ----------------------------
with engine.begin() as conn:
    conn.execute(text(create_dim_table))
    conn.execute(text(create_fact_table))

print("Tables created successfully")