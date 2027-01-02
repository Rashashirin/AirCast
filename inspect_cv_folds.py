import pandas as pd
from sklearn.model_selection import TimeSeriesSplit

print("\n========== AIRCAST CV FOLD INVESTIGATION ==========")

df = pd.read_csv("data/processed/aircast_train.csv")
df = df.sort_values("date").reset_index(drop=True)

tscv = TimeSeriesSplit(n_splits=5)

for fold_number, (train_idx, val_idx) in enumerate(tscv.split(df), start=1):

    validation = df.iloc[val_idx].copy()

    validation["target_date"] = pd.to_datetime(
        validation["target_date"]
    )

    print(f"\n========== FOLD {fold_number} ==========")

    print("Validation records:", len(validation))
    print("First prediction date:", validation["target_date"].min().date())
    print("Last prediction date:", validation["target_date"].max().date())

    print("\nActual PM2.5 statistics:")
    print(validation["target_pm25"].describe().round(2))

    print("\nHighest 10 actual PM2.5 readings:")

    highest = validation.nlargest(
        10,
        "target_pm25"
    )[["target_date", "target_pm25"]]

    print(highest.to_string(index=False))

print("\n========== INVESTIGATION COMPLETE ==========")