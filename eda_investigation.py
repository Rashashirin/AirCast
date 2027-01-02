
import pandas as pd

print("\n========== AIRCAST EDA INVESTIGATION ==========")

# Load cleaned dataset
df = pd.read_csv("data/processed/plammoodu_cleaned.csv")
df["date"] = pd.to_datetime(df["date"])

# Extract year and month
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# ------------------------------------------
# 1. MONTHLY AVERAGES FOR EACH YEAR
# ------------------------------------------

print("\n1. MONTHLY PM2.5 AVERAGES BY YEAR")

monthly_yearly = df.pivot_table(
    index="month",
    columns="year",
    values="pm25",
    aggfunc="mean"
)

print(monthly_yearly.round(2).to_string())

# ------------------------------------------
# 2. MONTHLY MEDIANS FOR EACH YEAR
# ------------------------------------------

print("\n2. MONTHLY PM2.5 MEDIANS BY YEAR")

monthly_median = df.pivot_table(
    index="month",
    columns="year",
    values="pm25",
    aggfunc="median"
)

print(monthly_median.round(2).to_string())

# ------------------------------------------
# 3. COMPARE AVERAGES WITH AND WITHOUT
#    EXTREME READINGS
# ------------------------------------------

print("\n3. EFFECT OF EXTREME READINGS")

normal_data = df[df["pm25_review_flag"] == False]

comparison = pd.DataFrame({
    "Original average": df.groupby("month")["pm25"].mean(),
    "Average without flagged readings":
        normal_data.groupby("month")["pm25"].mean()
})

print(comparison.round(2))

# ------------------------------------------
# 4. INVESTIGATE MARCH 2025
# ------------------------------------------

print("\n4. MARCH 2025 DAILY READINGS")

march_2025 = df[
    (df["year"] == 2025) &
    (df["month"] == 3)
].sort_values("date")

print(
    march_2025[
        ["date", "pm25", "coverage_capped",
         "temperature_2m_mean", "relative_humidity_2m_mean",
         "precipitation_sum", "wind_speed_10m_mean",
         "pm25_review_flag"]
    ].to_string(index=False)
)

print("\nMarch 2025 statistics:")
print(march_2025["pm25"].describe().round(2))

# ------------------------------------------
# 5. COMPARE EXTREME AND NORMAL READINGS
# ------------------------------------------

print("\n5. EXTREME READING COUNT BY YEAR")

print(
    df[df["pm25_review_flag"]]
    .groupby("year")
    .size()
)

print("\n========== INVESTIGATION COMPLETE ==========")
