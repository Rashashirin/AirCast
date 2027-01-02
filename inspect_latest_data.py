
import pandas as pd
from pathlib import Path

files = {
    "Raw PM2.5": "data/raw/plammoodu_pm25_daily.csv",
    "Cleaned PM2.5": "data/processed/plammoodu_cleaned.csv",
    "Weather": "data/raw/plammoodu_weather_daily.csv"
}

print("\n========== LATEST AIRCAST DATA ==========")

for name, path in files.items():

    print(f"\n--- {name} ---")

    if not Path(path).exists():
        print("File not found:", path)
        continue

    df = pd.read_csv(path)

    df["date"] = pd.to_datetime(df["date"])

    print("Total records:", len(df))
    print("First date:", df["date"].min().date())
    print("Last date:", df["date"].max().date())

    print("\nLatest 10 records:")

    print(
        df.sort_values("date")
        .tail(10)
        .to_string(index=False)
    )

    if "pm25" in df.columns:
        print("\nMissing PM2.5 values:", df["pm25"].isna().sum())

    print("\nMissing values in each column:")
    print(df.isna().sum().to_string())

print("\n========== INSPECTION COMPLETE ==========")
