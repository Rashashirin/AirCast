import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ==========================================
# AIRCAST - EXPLORATORY DATA ANALYSIS
# ==========================================

print("\n========== AIRCAST EDA ==========")

# 1. Load the cleaned dataset
file_path = "data/processed/plammoodu_cleaned.csv"
df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"])

# 2. Create a folder for graphs
output_folder = Path("reports/figures")
output_folder.mkdir(parents=True, exist_ok=True)

# Set a consistent graph appearance
sns.set_theme(style="whitegrid")

# ==========================================
# ANALYSIS 1: GENERAL STATISTICS
# ==========================================

print("\n1. GENERAL DATASET INFORMATION")

print("Total records:", len(df))
print("Date range:", df["date"].min(), "to", df["date"].max())

print("\nPM2.5 descriptive statistics:")
print(df["pm25"].describe())

print("\nAverage PM2.5 by year:")
print(df.groupby(df["date"].dt.year)["pm25"].mean().round(2))

print("\nNumber of records by year:")
print(df.groupby(df["date"].dt.year).size())

# ==========================================
# ANALYSIS 2: PM2.5 OVER TIME
# ==========================================

print("\n2. CREATING PM2.5 TIME-SERIES GRAPH")

# Create a complete daily calendar.
# Missing measurement dates remain NaN, so the line breaks at gaps.
daily_calendar = df.set_index("date")["pm25"].asfreq("D")

plt.figure(figsize=(14, 6))
plt.plot(daily_calendar.index, daily_calendar.values, linewidth=0.8)
plt.title("Daily PM2.5 Levels - Plammoodu Station")
plt.xlabel("Date")
plt.ylabel("PM2.5 (µg/m³)")
plt.tight_layout()

plt.savefig(output_folder / "pm25_time_series.png", dpi=300)
plt.close()

# ==========================================
# ANALYSIS 3: PM2.5 DISTRIBUTION
# ==========================================

print("\n3. CREATING PM2.5 DISTRIBUTION GRAPHS")

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

sns.histplot(data=df, x="pm25", bins=40, kde=True, ax=axes[0])
axes[0].set_title("Distribution of PM2.5 Readings")
axes[0].set_xlabel("PM2.5 (µg/m³)")

sns.boxplot(data=df, y="pm25", ax=axes[1])
axes[1].set_title("PM2.5 Boxplot")
axes[1].set_ylabel("PM2.5 (µg/m³)")

plt.tight_layout()
plt.savefig(output_folder / "pm25_distribution.png", dpi=300)
plt.close()

# ==========================================
# ANALYSIS 4: MONTHLY PATTERNS
# ==========================================

print("\n4. CREATING MONTHLY PM2.5 GRAPH")

df["month"] = df["date"].dt.month

monthly_average = df.groupby("month")["pm25"].mean()

month_names = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

plt.figure(figsize=(12, 5))
sns.barplot(x=month_names, y=monthly_average.values)
plt.title("Average PM2.5 by Calendar Month")
plt.xlabel("Month")
plt.ylabel("Average PM2.5 (µg/m³)")
plt.tight_layout()

plt.savefig(output_folder / "monthly_pm25.png", dpi=300)
plt.close()

print("\nAverage PM2.5 by month:")
print(monthly_average.round(2))

# ==========================================
# ANALYSIS 5: PM2.5 AND WEATHER RELATIONSHIPS
# ==========================================

print("\n5. CREATING WEATHER RELATIONSHIP GRAPHS")

weather_variables = [
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean"
]

fig, axes = plt.subplots(2, 2, figsize=(13, 10))
axes = axes.flatten()

for i, column in enumerate(weather_variables):
    sns.scatterplot(
        data=df,
        x=column,
        y="pm25",
        alpha=0.5,
        ax=axes[i]
    )
    axes[i].set_title(f"PM2.5 vs {column}")

plt.tight_layout()
plt.savefig(output_folder / "pm25_weather_relationships.png", dpi=300)
plt.close()

# ==========================================
# ANALYSIS 6: CORRELATION HEATMAP
# ==========================================

print("\n6. CREATING CORRELATION HEATMAP")

correlation_columns = [
    "pm25",
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "pressure_msl_mean",
    "cloud_cover_mean"
]

correlation_matrix = df[correlation_columns].corr()

print("\nCorrelation with PM2.5:")
print(correlation_matrix["pm25"].sort_values(ascending=False).round(3))

plt.figure(figsize=(10, 7))
sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    center=0,
    fmt=".2f"
)

plt.title("Correlation Between PM2.5 and Weather Variables")
plt.tight_layout()

plt.savefig(output_folder / "correlation_heatmap.png", dpi=300)
plt.close()

# ==========================================
# ANALYSIS 7: EXTREME PM2.5 READINGS
# ==========================================

print("\n7. EXTREME PM2.5 READINGS")

extreme_records = df[df["pm25_review_flag"] == True][
    ["date", "pm25", "coverage_capped"]
].sort_values("pm25", ascending=False)

print(extreme_records.to_string(index=False))

print("\n========== EDA COMPLETE ==========")
print("All graphs saved in:", output_folder)