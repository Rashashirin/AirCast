
import pandas as pd

print("\n========== AIRCAST TRAIN-TEST SPLIT ==========")

# 1. Load feature-engineered dataset
df = pd.read_csv("data/processed/aircast_features.csv")

df["date"] = pd.to_datetime(df["date"])

# 2. Sort chronologically
df = df.sort_values("date").reset_index(drop=True)

# 3. Add the actual target date
df["target_date"] = df["date"] + pd.Timedelta(days=1)

# 4. Calculate 80/20 split
split_index = int(len(df) * 0.80)

train_df = df.iloc[:split_index].copy()
test_df = df.iloc[split_index:].copy()

# 5. Check chronological separation
print("\n1. DATASET SIZES")
print("Total records:", len(df))
print("Training records:", len(train_df))
print("Testing records:", len(test_df))

print("\n2. TRAINING PERIOD")
print("Start:", train_df["date"].min().date())
print("End:", train_df["date"].max().date())

print("\n3. TESTING PERIOD")
print("Start:", test_df["date"].min().date())
print("End:", test_df["date"].max().date())

# 6. Verify ordering
print("\n4. CHRONOLOGICAL VALIDATION")

print(
    "Training dates sorted:",
    train_df["date"].is_monotonic_increasing
)

print(
    "Testing dates sorted:",
    test_df["date"].is_monotonic_increasing
)

print(
    "Training precedes testing:",
    train_df["date"].max() < test_df["date"].min()
)

# 7. Check missing feature values
feature_columns = [
    column for column in df.columns
    if column not in ["date", "target_date", "target_pm25"]
]

print("\n5. MISSING FEATURE VALUES")
print(
    "Training missing values:",
    train_df[feature_columns].isna().sum().sum()
)

print(
    "Testing missing values:",
    test_df[feature_columns].isna().sum().sum()
)

# 8. Save datasets
train_df.to_csv(
    "data/processed/aircast_train.csv",
    index=False
)

test_df.to_csv(
    "data/processed/aircast_test.csv",
    index=False
)

print("\n6. FILES SAVED")
print("data/processed/aircast_train.csv")
print("data/processed/aircast_test.csv")

print("\n========== TRAIN-TEST SPLIT COMPLETE ==========")
