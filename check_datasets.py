
import pandas as pd

# Load both datasets
pm25 = pd.read_csv("data/raw/plammoodu_pm25_daily.csv")
weather = pd.read_csv("data/raw/plammoodu_weather_daily.csv")

# Convert date columns into proper dates
pm25["date"] = pd.to_datetime(pm25["date"])
weather["date"] = pd.to_datetime(weather["date"])

print("=" * 50)
print("AIRCAST DATASET VERIFICATION")
print("=" * 50)

# 1. Dataset sizes
print("\n1. DATASET SIZES")
print("PM2.5 records:", len(pm25))
print("Weather records:", len(weather))

# 2. Date ranges
print("\n2. DATE RANGES")
print("PM2.5:", pm25["date"].min().date(), "to", pm25["date"].max().date())
print("Weather:", weather["date"].min().date(), "to", weather["date"].max().date())

# 3. Duplicate dates
print("\n3. DUPLICATE DATES")
print("PM2.5 duplicate dates:", pm25["date"].duplicated().sum())
print("Weather duplicate dates:", weather["date"].duplicated().sum())

# 4. Missing values
print("\n4. MISSING VALUES")
print("\nPM2.5:")
print(pm25.isnull().sum())

print("\nWeather:")
print(weather.isnull().sum())

# 5. Date overlap
print("\n5. DATE OVERLAP")
common_dates = set(pm25["date"]) & set(weather["date"])
print("Dates present in both datasets:", len(common_dates))

# 6. PM2.5 coverage
print("\n6. PM2.5 DATA COVERAGE")
print("Average coverage:", round(pm25["coverage_capped"].mean(), 2), "%")
print("Days with at least 75% coverage:",
      (pm25["coverage_capped"] >= 75).sum())
print("Days with at least 90% coverage:",
      (pm25["coverage_capped"] >= 90).sum())

# 7. Weather date continuity
print("\n7. WEATHER DATE CONTINUITY")
expected_days = (
    weather["date"].max() - weather["date"].min()
).days + 1

print("Expected calendar days:", expected_days)
print("Actual weather records:", len(weather))
print("Missing calendar days:", expected_days - weather["date"].nunique())

print("\n" + "=" * 50)
print("VERIFICATION COMPLETE")
print("=" * 50)
