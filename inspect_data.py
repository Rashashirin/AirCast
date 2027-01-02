
import pandas as pd

# --------------------------------------------------
# 1. LOAD THE COMBINED DATASET
# --------------------------------------------------

file_path = "data/interim/plammoodu_combined_raw.csv"

df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"], errors="coerce")

print("\n========== AIRCAST DATA INSPECTION ==========")

print("\n1. DATASET OVERVIEW")
print("--------------------------------------------")
print("Shape:", df.shape)
print("First date:", df["date"].min())
print("Last date:", df["date"].max())
print("Total records:", len(df))


# --------------------------------------------------
# 2. CHECK DATA QUALITY
# --------------------------------------------------

print("\n2. DATA QUALITY")
print("--------------------------------------------")

print("Duplicate dates:", df["date"].duplicated().sum())
print("Missing values per column:")
print(df.isnull().sum())


# --------------------------------------------------
# 3. PM2.5 DISTRIBUTION
# --------------------------------------------------

print("\n3. PM2.5 STATISTICS")
print("--------------------------------------------")

print(df["pm25"].describe())

print("\nPM2.5 readings below zero:",
      (df["pm25"] < 0).sum())

print("PM2.5 readings equal to zero:",
      (df["pm25"] == 0).sum())

print("PM2.5 readings above 100:",
      (df["pm25"] > 100).sum())

print("PM2.5 readings above 150:",
      (df["pm25"] > 150).sum())

print("PM2.5 readings above 250:",
      (df["pm25"] > 250).sum())


# --------------------------------------------------
# 4. MEASUREMENT COVERAGE
# --------------------------------------------------

print("\n4. PM2.5 MEASUREMENT COVERAGE")
print("--------------------------------------------")

print(df["coverage_percent"].describe())

print("\nCoverage below 50%:",
      (df["coverage_percent"] < 50).sum())

print("Coverage below 75%:",
      (df["coverage_percent"] < 75).sum())

print("Coverage below 90%:",
      (df["coverage_percent"] < 90).sum())

print("Coverage at least 75%:",
      (df["coverage_percent"] >= 75).sum())


# --------------------------------------------------
# 5. CHECK WEATHER VARIABLES
# --------------------------------------------------

weather_columns = [
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "wind_direction_10m_dominant",
    "pressure_msl_mean",
    "cloud_cover_mean"
]

print("\n5. WEATHER VARIABLE STATISTICS")
print("--------------------------------------------")

print(df[weather_columns].describe().round(2))


# --------------------------------------------------
# 6. INVESTIGATE MISSING CALENDAR DATES
# --------------------------------------------------

print("\n6. HISTORICAL DATA GAPS")
print("--------------------------------------------")

all_dates = pd.date_range(
    start=df["date"].min(),
    end=df["date"].max(),
    freq="D"
)

existing_dates = pd.DatetimeIndex(df["date"].dropna())

missing_dates = all_dates.difference(existing_dates)

print("Expected calendar days:", len(all_dates))
print("Available PM2.5 days:", len(existing_dates))
print("Missing calendar days:", len(missing_dates))

# Identify consecutive missing periods

missing_df = pd.DataFrame({"date": missing_dates})

if not missing_df.empty:

    missing_df["group"] = (
        missing_df["date"].diff().dt.days.ne(1).cumsum()
    )

    gaps = missing_df.groupby("group").agg(
        start_date=("date", "min"),
        end_date=("date", "max"),
        missing_days=("date", "count")
    ).reset_index(drop=True)

    print("\nMissing periods lasting 7 days or more:")
    print(gaps[gaps["missing_days"] >= 7].to_string(index=False))

else:
    print("No missing calendar dates found.")


# --------------------------------------------------
# 7. SHOW THE HIGHEST PM2.5 READINGS
# --------------------------------------------------

print("\n7. TOP 10 HIGHEST PM2.5 READINGS")
print("--------------------------------------------")

print(
    df.nlargest(10, "pm25")[
        ["date", "pm25", "coverage_percent"]
    ].to_string(index=False)
)


# --------------------------------------------------
# 8. SHOW THE LOWEST PM2.5 READINGS
# --------------------------------------------------

print("\n8. TOP 10 LOWEST PM2.5 READINGS")
print("--------------------------------------------")

print(
    df.nsmallest(10, "pm25")[
        ["date", "pm25", "coverage_percent"]
    ].to_string(index=False)
)


print("\n========== INSPECTION COMPLETE ==========")
