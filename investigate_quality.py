
import pandas as pd

# Load dataset
df = pd.read_csv("data/interim/plammoodu_combined_raw.csv")

df["date"] = pd.to_datetime(df["date"])

# --------------------------------------------------
# 1. INVESTIGATE COVERAGE COLUMNS
# --------------------------------------------------

print("\n========== COVERAGE INVESTIGATION ==========")

print("\nOriginal coverage statistics:")
print(df["coverage_percent"].describe())

print("\nCapped coverage statistics:")
print(df["coverage_capped"].describe())

print("\nCapped coverage above 100:",
      (df["coverage_capped"] > 100).sum())

print("Capped coverage below 0:",
      (df["coverage_capped"] < 0).sum())

print("\nFirst 10 coverage comparisons:")

print(
    df[
        ["date", "observed_count", "expected_count",
         "coverage_percent", "coverage_capped"]
    ].head(10).to_string(index=False)
)


# --------------------------------------------------
# 2. INVESTIGATE ZERO PM2.5 READINGS
# --------------------------------------------------

print("\n========== ZERO PM2.5 INVESTIGATION ==========")

zero_readings = df[df["pm25"] == 0]

print("Total zero readings:", len(zero_readings))

print(
    zero_readings[
        ["date", "pm25", "coverage_percent",
         "coverage_capped", "observed_count",
         "expected_count"]
    ].to_string(index=False)
)


# --------------------------------------------------
# 3. INVESTIGATE EXTREME PM2.5 READINGS
# --------------------------------------------------

print("\n========== EXTREME PM2.5 INVESTIGATION ==========")

high_readings = df[df["pm25"] > 250].copy()

print("Readings above 250:", len(high_readings))

print(
    high_readings[
        ["date", "pm25", "coverage_percent",
         "coverage_capped", "observed_count",
         "expected_count"]
    ].sort_values("date").to_string(index=False)
)


# --------------------------------------------------
# 4. MONTHLY EXTREME READING COUNTS
# --------------------------------------------------

print("\n========== MONTHLY EXTREME READING COUNTS ==========")

high_readings["month"] = (
    high_readings["date"].dt.to_period("M")
)

print(
    high_readings.groupby("month").size().to_string()
)


# --------------------------------------------------
# 5. WEATHER RANGE VALIDATION
# --------------------------------------------------

print("\n========== WEATHER RANGE CHECK ==========")

checks = {
    "temperature_2m_mean": (0, 45),
    "relative_humidity_2m_mean": (0, 100),
    "precipitation_sum": (0, None),
    "wind_speed_10m_mean": (0, None),
    "wind_direction_10m_dominant": (0, 360),
    "pressure_msl_mean": (900, 1100),
    "cloud_cover_mean": (0, 100)
}

for column, limits in checks.items():

    lower, upper = limits

    invalid = pd.Series(False, index=df.index)

    if lower is not None:
        invalid |= df[column] < lower

    if upper is not None:
        invalid |= df[column] > upper

    print(
        f"{column}: {invalid.sum()} values outside "
        f"the broad screening range"
    )


print("\n========== INVESTIGATION COMPLETE ==========")
