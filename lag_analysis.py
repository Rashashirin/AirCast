
import pandas as pd

print("\n========== AIRCAST LAG ANALYSIS ==========")

# 1. Load cleaned dataset
df = pd.read_csv("data/processed/plammoodu_cleaned.csv")
df["date"] = pd.to_datetime(df["date"])

# 2. Create a complete daily calendar.
# Missing measurement dates will remain empty (NaN).
df = df.set_index("date").asfreq("D")

# 3. Create previous-day PM2.5 values.
for lag in range(1, 8):
    df[f"pm25_lag_{lag}"] = df["pm25"].shift(lag)

print("\n1. AVAILABLE CONSECUTIVE-DAY PAIRS")

for lag in range(1, 8):
    column = f"pm25_lag_{lag}"
    valid_pairs = df[["pm25", column]].dropna()

    print(
        f"Previous {lag} day(s): "
        f"{len(valid_pairs)} valid pairs"
    )

# 4. Calculate correlations between today's PM2.5
# and PM2.5 from previous days.
print("\n2. CORRELATION WITH PREVIOUS DAYS")

for lag in range(1, 8):
    column = f"pm25_lag_{lag}"
    valid_pairs = df[["pm25", column]].dropna()

    if len(valid_pairs) >= 2:
        pearson = valid_pairs["pm25"].corr(
            valid_pairs[column],
            method="pearson"
        )

        spearman = valid_pairs["pm25"].corr(
            valid_pairs[column],
            method="spearman"
        )

        print(
            f"Lag {lag}: "
            f"Pearson = {pearson:.3f}, "
            f"Spearman = {spearman:.3f}"
        )

# 5. Investigate what happens after extreme readings.
print("\n3. WHAT HAPPENS AFTER EXTREME READINGS?")

extreme_dates = df.index[
    df["pm25_review_flag"] == True
]

for date in extreme_dates:
    next_date = date + pd.Timedelta(days=1)

    previous_value = df.loc[date, "pm25"]
    next_value = df.loc[next_date, "pm25"]

    if pd.notna(next_value):
        print(
            f"{date.date()}: {previous_value:.1f} "
            f"-> Next day: {next_value:.1f}"
        )
    else:
        print(
            f"{date.date()}: {previous_value:.1f} "
            "-> Next day: No measurement"
        )

# 6. Compare consecutive-day readings.
print("\n4. CONSECUTIVE-DAY SUMMARY")

consecutive = df[["pm25", "pm25_lag_1"]].dropna()

if not consecutive.empty:
    print("Valid consecutive pairs:", len(consecutive))
    print(
        "Average previous-day PM2.5:",
        round(consecutive["pm25_lag_1"].mean(), 2)
    )
    print(
        "Average current-day PM2.5:",
        round(consecutive["pm25"].mean(), 2)
    )

print("\n========== LAG ANALYSIS COMPLETE ==========")
