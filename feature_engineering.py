
import pandas as pd
import numpy as np

print("\n========== AIRCAST FEATURE ENGINEERING ==========")

# --------------------------------------------------
# 1. LOAD THE CLEANED PM2.5 AND WEATHER DATASETS
# --------------------------------------------------

pm25_df = pd.read_csv(
    "data/processed/plammoodu_cleaned.csv"
)

weather_df = pd.read_csv(
    "data/raw/plammoodu_weather_daily.csv"
)

pm25_df["date"] = pd.to_datetime(pm25_df["date"])
weather_df["date"] = pd.to_datetime(weather_df["date"])

# Keep only the PM2.5 information we need.
pm25_df = pm25_df[["date", "pm25"]]

# --------------------------------------------------
# 2. CREATE A COMPLETE DAILY CALENDAR
# --------------------------------------------------

start_date = pm25_df["date"].min()
end_date = weather_df["date"].max()

calendar = pd.DataFrame({
    "date": pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )
})

# Add PM2.5 observations.
df = calendar.merge(
    pm25_df,
    on="date",
    how="left"
)

# Add weather observations.
df = df.merge(
    weather_df,
    on="date",
    how="left"
)

df = df.sort_values("date").reset_index(drop=True)

print("\n1. COMPLETE DAILY DATASET")
print("Total calendar days:", len(df))
print("Available PM2.5 readings:", df["pm25"].notna().sum())
print("Missing PM2.5 dates:", df["pm25"].isna().sum())
print("Missing weather values:", df.isna().sum().sum())

# --------------------------------------------------
# 3. CREATE LAG FEATURES
# --------------------------------------------------

# For a prediction made on day T:
# lag_1 = PM2.5 on day T
# lag_2 = PM2.5 on day T-1
# lag_3 = PM2.5 on day T-2
# and so on.

for lag in range(1, 8):
    df[f"pm25_lag_{lag}"] = df["pm25"].shift(lag - 1)

print("\n2. LAG FEATURES CREATED")

# --------------------------------------------------
# 4. CREATE ROLLING AVERAGES
# --------------------------------------------------

# These averages use the current day and earlier days.
# They never use future PM2.5 readings.

df["pm25_rolling_mean_3d"] = (
    df["pm25"].rolling(
        window=3,
        min_periods=2
    ).mean()
)

df["pm25_rolling_mean_7d"] = (
    df["pm25"].rolling(
        window=7,
        min_periods=3
    ).mean()
)

print("3-day and 7-day rolling averages created.")

# --------------------------------------------------
# 5. TRANSFORM WIND DIRECTION
# --------------------------------------------------

# Wind direction is circular, so convert degrees
# into sine and cosine features.

radians = np.deg2rad(
    df["wind_direction_10m_dominant"]
)

df["wind_direction_sin"] = np.sin(radians)
df["wind_direction_cos"] = np.cos(radians)

# Remove the original direction column.
df = df.drop(
    columns=["wind_direction_10m_dominant"]
)

print("Wind direction transformed.")

# --------------------------------------------------
# 6. CREATE CALENDAR FEATURES
# --------------------------------------------------

# The prediction is for the NEXT calendar day.

target_date = df["date"] + pd.Timedelta(days=1)

df["target_month"] = target_date.dt.month
df["target_day_of_week"] = target_date.dt.dayofweek
df["target_day_of_year"] = target_date.dt.dayofyear

# Cyclical calendar features help represent
# the repeating nature of months and days.

df["target_month_sin"] = np.sin(
    2 * np.pi * df["target_month"] / 12
)

df["target_month_cos"] = np.cos(
    2 * np.pi * df["target_month"] / 12
)

df["target_day_of_year_sin"] = np.sin(
    2 * np.pi * df["target_day_of_year"] / 365.25
)

df["target_day_of_year_cos"] = np.cos(
    2 * np.pi * df["target_day_of_year"] / 365.25
)

print("Calendar features created.")

# --------------------------------------------------
# 7. CREATE NEXT-DAY PREDICTION TARGET
# --------------------------------------------------

# Target is tomorrow's actual PM2.5.
df["target_pm25"] = df["pm25"].shift(-1)

# --------------------------------------------------
# 8. SELECT MODEL FEATURES
# --------------------------------------------------

feature_columns = [
    "pm25_lag_1",
    "pm25_lag_2",
    "pm25_lag_3",
    "pm25_lag_4",
    "pm25_lag_5",
    "pm25_lag_6",
    "pm25_lag_7",
    "pm25_rolling_mean_3d",
    "pm25_rolling_mean_7d",
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "pressure_msl_mean",
    "cloud_cover_mean",
    "wind_direction_sin",
    "wind_direction_cos",
    "target_month",
    "target_day_of_week",
    "target_day_of_year",
    "target_month_sin",
    "target_month_cos",
    "target_day_of_year_sin",
    "target_day_of_year_cos"
]

# Keep date for tracking and target for training.
feature_df = df[
    ["date"] + feature_columns + ["target_pm25"]
].copy()

# A training example needs:
# 1. Today's PM2.5 reading.
# 2. Tomorrow's actual PM2.5 reading.
feature_df = feature_df.dropna(
    subset=["pm25_lag_1", "target_pm25"]
)

# --------------------------------------------------
# 9. DISPLAY RESULTS
# --------------------------------------------------

print("\n4. FEATURE ENGINEERING SUMMARY")

print("Total usable prediction records:", len(feature_df))
print("Number of input features:", len(feature_columns))

print("\nFeature columns:")
for column in feature_columns:
    print("-", column)

print("\nMissing values in engineered dataset:")
print(feature_df.isna().sum())

print("\nFirst five engineered records:")
print(feature_df.head())

print("\nDataset shape:", feature_df.shape)

# --------------------------------------------------
# 10. SAVE FEATURE-ENGINEERED DATASET
# --------------------------------------------------

output_path = "data/processed/aircast_features.csv"

feature_df.to_csv(
    output_path,
    index=False
)

print("\nSaved successfully to:", output_path)

print("\n========== FEATURE ENGINEERING COMPLETE ==========")
