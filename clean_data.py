
import pandas as pd
from pathlib import Path

# ==================================================
# AIRCAST - STAGE 3
# DATA CLEANING AND PREPROCESSING
# ==================================================

print("\n========== AIRCAST DATA CLEANING ==========")

# --------------------------------------------------
# 1. LOAD ORIGINAL DATASET
# --------------------------------------------------

input_path = "data/interim/plammoodu_combined_raw.csv"
output_path = "data/processed/plammoodu_cleaned.csv"

df = pd.read_csv(input_path)

print("\nOriginal records:", len(df))

# --------------------------------------------------
# 2. CONVERT DATE COLUMN
# --------------------------------------------------

df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

# Remove invalid dates
df = df.dropna(subset=["date"])

# --------------------------------------------------
# 3. REMOVE DUPLICATE DATES
# --------------------------------------------------

before = len(df)

df = df.drop_duplicates(
    subset=["date"],
    keep="first"
)

print("Duplicate records removed:", before - len(df))

# --------------------------------------------------
# 4. CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "date",
    "pm25",
    "coverage_percent",
    "observed_count",
    "expected_count",
    "coverage_capped",
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "wind_direction_10m_dominant",
    "pressure_msl_mean",
    "cloud_cover_mean"
]

before = len(df)

df = df.dropna(
    subset=required_columns
)

print("Incomplete records removed:", before - len(df))

# --------------------------------------------------
# 5. REMOVE INVALID PM2.5 VALUES
# --------------------------------------------------

before = len(df)

df = df[df["pm25"] >= 0]

print("Negative PM2.5 records removed:", before - len(df))

# --------------------------------------------------
# 6. VALIDATE COVERAGE
# --------------------------------------------------

before = len(df)

df = df[
    (df["coverage_capped"] >= 0) &
    (df["coverage_capped"] <= 100)
]

print("Invalid coverage records removed:", before - len(df))

# --------------------------------------------------
# 7. VALIDATE WEATHER VALUES
# --------------------------------------------------

weather_checks = {
    "temperature_2m_mean": (0, 45),
    "relative_humidity_2m_mean": (0, 100),
    "precipitation_sum": (0, None),
    "wind_speed_10m_mean": (0, None),
    "wind_direction_10m_dominant": (0, 360),
    "pressure_msl_mean": (900, 1100),
    "cloud_cover_mean": (0, 100)
}

valid_weather = pd.Series(True, index=df.index)

for column, limits in weather_checks.items():

    lower, upper = limits

    if lower is not None:
        valid_weather &= df[column] >= lower

    if upper is not None:
        valid_weather &= df[column] <= upper

before = len(df)

df = df[valid_weather]

print("Invalid weather records removed:", before - len(df))

# --------------------------------------------------
# 8. APPLY 75% COVERAGE THRESHOLD
# --------------------------------------------------

before = len(df)

df = df[df["coverage_capped"] >= 75]

print("Low coverage records removed:", before - len(df))

# --------------------------------------------------
# 9. FLAG EXTREME PM2.5 READINGS
# --------------------------------------------------

df["pm25_review_flag"] = df["pm25"] > 250

print(
    "Extreme PM2.5 readings flagged:",
    df["pm25_review_flag"].sum()
)

# --------------------------------------------------
# 10. SORT RECORDS CHRONOLOGICALLY
# --------------------------------------------------

df = df.sort_values("date").reset_index(drop=True)

# --------------------------------------------------
# 11. SAVE CLEANED DATASET
# --------------------------------------------------

Path("data/processed").mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(output_path, index=False)

# --------------------------------------------------
# 12. FINAL VALIDATION
# --------------------------------------------------

print("\n========== CLEANING SUMMARY ==========")

print("Final records:", len(df))
print("Final columns:", len(df.columns))

print("First date:", df["date"].min())
print("Last date:", df["date"].max())

print(
    "Minimum coverage:",
    df["coverage_capped"].min()
)

print(
    "Maximum coverage:",
    df["coverage_capped"].max()
)

print(
    "Missing values:",
    df.isnull().sum().sum()
)

print(
    "Duplicate dates:",
    df["date"].duplicated().sum()
)

print(
    "Zero PM2.5 readings retained:",
    (df["pm25"] == 0).sum()
)

print(
    "Extreme PM2.5 readings retained:",
    df["pm25_review_flag"].sum()
)

print("\nSaved successfully to:", output_path)

print("\n========== CLEANING COMPLETE ==========")
