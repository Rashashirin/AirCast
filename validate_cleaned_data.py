
import pandas as pd

# Load cleaned dataset
file_path = "data/processed/plammoodu_cleaned.csv"

df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"])

print("\n========== AIRCAST FINAL VALIDATION ==========")

# 1. Dataset dimensions
print("\n1. DATASET SIZE")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# 2. Date range
print("\n2. DATE RANGE")
print("First date:", df["date"].min())
print("Last date:", df["date"].max())

# 3. Missing values
print("\n3. MISSING VALUES")
print(df.isnull().sum())

# 4. Duplicate dates
print("\n4. DUPLICATE DATES")
print(df["date"].duplicated().sum())

# 5. Coverage validation
print("\n5. COVERAGE VALIDATION")
print("Minimum:", df["coverage_capped"].min())
print("Maximum:", df["coverage_capped"].max())
print("Below 75%:", (df["coverage_capped"] < 75).sum())

# 6. PM2.5 validation
print("\n6. PM2.5 VALIDATION")
print("Negative values:", (df["pm25"] < 0).sum())
print("Zero values:", (df["pm25"] == 0).sum())
print("Maximum:", df["pm25"].max())

# 7. Extreme readings
print("\n7. EXTREME READING FLAGS")
print(df["pm25_review_flag"].value_counts())

# 8. Chronological order
print("\n8. DATE ORDER")
print("Chronologically sorted:",
      df["date"].is_monotonic_increasing)

# 9. Final checks
checks = {
    "No missing values": df.isnull().sum().sum() == 0,
    "No duplicate dates": df["date"].duplicated().sum() == 0,
    "Coverage at least 75%": (df["coverage_capped"] >= 75).all(),
    "No negative PM2.5": (df["pm25"] >= 0).all(),
    "Dates sorted": df["date"].is_monotonic_increasing,
    "No negative rainfall": (df["precipitation_sum"] >= 0).all()
}

print("\n9. FINAL CHECKLIST")

for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

print("\n========== VALIDATION COMPLETE ==========")
