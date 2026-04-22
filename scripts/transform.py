import pandas as pd
import os

PIPELINE_DATE_RAW = "01-01-2021"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_FILE = f"{PIPELINE_DATE_RAW}.csv"
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", RAW_FILE)

PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

# Load data
df = pd.read_csv(RAW_PATH, dtype={"FIPS" : "string"})

# Standardize column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# Fill text-based columns
text_cols = ["admin2", "province_state", "fips"]
for col in text_cols:
    if col in df.columns:
        df[col] = df[col].fillna("")

# Fill numeric columns safely
numeric_cols = ["recovered", "incident_rate", "case_fatality_ratio"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = df[col].fillna(0)

# Fix FIPS
#df["fips"] = df["fips"].astype(str)

PIPELINE_DATE = pd.to_datetime(PIPELINE_DATE_RAW, format="%m-%d-%Y").strftime("%d-%m-%Y")

df["last_update"] = pd.to_datetime(df["last_update"]).dt.strftime("%d-%m-%Y")

# Dimension Table

dim_df = df[[
    "combined_key",
    "country_region",
    "province_state",
    "admin2",
    "fips",
    "lat",
    "long_"
]].drop_duplicates().copy()

#Fact Table

fact_df = df[[
    "combined_key",
    "confirmed",
    "deaths",
    "recovered",
    "active",
    "incident_rate",
    "case_fatality_ratio",
    "last_update"
]].copy()

# Add date
fact_df["pipeline_date"] = PIPELINE_DATE

#Save Outputs
os.makedirs(PROCESSED_DIR, exist_ok=True)

fact_file = os.path.join(PROCESSED_DIR, f"fact_{PIPELINE_DATE_RAW}.csv")
dim_file = os.path.join(PROCESSED_DIR, "dim_location.csv")

fact_df.to_csv(fact_file, index=False)
dim_df.to_csv(dim_file, index=False)

print("Transformation complete")