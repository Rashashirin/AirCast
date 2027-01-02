import pandas as pd
import numpy as np
import joblib

from sklearn.metrics import mean_absolute_error, mean_squared_error

print("\n========== AIRCAST MODEL ANALYSIS ==========")

# 1. LOAD DATA AND SAVED MODEL

train_df = pd.read_csv("data/processed/aircast_train.csv")
test_df = pd.read_csv("data/processed/aircast_test.csv")

predictions_df = pd.read_csv(
    "data/processed/tuned_rf_predictions.csv"
)

model = joblib.load("models/random_forest_final.joblib")

# 2. PREPARE FEATURE NAMES

excluded_columns = [
    "date",
    "target_date",
    "target_pm25"
]

feature_columns = [
    col for col in train_df.columns
    if col not in excluded_columns
]

# 3. FEATURE IMPORTANCE

forest = model.named_steps["model"]

importance_df = pd.DataFrame({
    "Feature": feature_columns,
    "Importance": forest.feature_importances_
})

importance_df = importance_df.sort_values(
    "Importance",
    ascending=False
)

print("\n========== TOP 15 IMPORTANT FEATURES ==========")

print(
    importance_df.head(15).to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)

importance_df.to_csv(
    "data/processed/feature_importance.csv",
    index=False
)

# 4. CALCULATE PREDICTION ERRORS

predictions_df["error"] = (
    predictions_df["actual_pm25"]
    - predictions_df["tuned_rf_prediction"]
)

predictions_df["absolute_error"] = (
    predictions_df["error"].abs()
)

predictions_df["target_date"] = pd.to_datetime(
    predictions_df["target_date"]
)

# 5. FIND THE LARGEST PREDICTION ERRORS

print("\n========== TOP 15 LARGEST PREDICTION ERRORS ==========")

largest_errors = predictions_df.nlargest(
    15,
    "absolute_error"
)

print(
    largest_errors[
        [
            "target_date",
            "actual_pm25",
            "tuned_rf_prediction",
            "error",
            "absolute_error"
        ]
    ].to_string(
        index=False,
        float_format=lambda x: f"{x:.2f}"
    )
)

# 6. SAVE ERROR ANALYSIS

predictions_df.to_csv(
    "data/processed/tuned_rf_error_analysis.csv",
    index=False
)

# 7. PERFORMANCE ON ORDINARY AND EXTREME DAYS

ordinary = predictions_df[
    predictions_df["actual_pm25"] <= 250
]

extreme = predictions_df[
    predictions_df["actual_pm25"] > 250
]

print("\n========== PERFORMANCE BY POLLUTION LEVEL ==========")

for name, subset in [
    ("All test records", predictions_df),
    ("PM2.5 <= 250", ordinary),
    ("PM2.5 > 250", extreme)
]:

    if len(subset) == 0:
        print(f"\n{name}: No records")
        continue

    mae = mean_absolute_error(
        subset["actual_pm25"],
        subset["tuned_rf_prediction"]
    )

    rmse = np.sqrt(
        mean_squared_error(
            subset["actual_pm25"],
            subset["tuned_rf_prediction"]
        )
    )

    print(f"\n{name}")
    print("Records:", len(subset))
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))

print("\nSaved:")
print("- data/processed/feature_importance.csv")
print("- data/processed/tuned_rf_error_analysis.csv")

print("\n========== MODEL ANALYSIS COMPLETE ==========")