
import pandas as pd
import os

# Load the original datasets
pm25 = pd.read_csv("data/raw/plammoodu_pm25_daily.csv")
weather = pd.read_csv("data/raw/plammoodu_weather_daily.csv")

# Convert date columns
pm25["date"] = pd.to_datetime(pm25["date"])
weather["date"] = pd.to_datetime(weather["date"])

# Combine using PM2.5 dates as the reference
combined = pd.merge(
    pm25,
    weather,
    on="date",
    how="left",
    validate="one_to_one"
)

# Create output folder
os.makedirs("data/interim", exist_ok=True)

# Save combined dataset
output_path = "data/interim/plammoodu_combined_raw.csv"
combined.to_csv(output_path, index=False)

print("DATASET MERGE COMPLETE!")
print("Total records:", len(combined))
print("Total columns:", len(combined.columns))

print("\nMissing values:")
print(combined.isnull().sum())

print("\nFirst five records:")
print(combined.head().to_string(index=False))

print("\nSaved to:", output_path)
