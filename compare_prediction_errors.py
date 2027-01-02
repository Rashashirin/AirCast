import pandas as pd
import numpy as np

from sklearn.metrics import mean_absolute_error, mean_squared_error

print("\n========== AIRCAST PREDICTION ERROR COMPARISON ==========")

# 1. LOAD ALL PREDICTION FILES

baseline = pd.read_csv(
    "data/processed/baseline_predictions.csv"
)

ml = pd.read_csv(
    "data/processed/ml_predictions.csv"
)

tuned = pd.read_csv(
    "data/processed/tuned_rf_predictions.csv"
)

# 2. COMBINE PREDICTIONS BY TARGET DATE

df = baseline[
    [
        "target_date",
        "actual_pm25",
        "persistence_prediction",
        "rolling_3d_prediction",
        "rolling_7d_prediction"
    ]
].copy()

df = df.merge(
    ml[
        [
            "target_date",
            "linear_regression_prediction",
            "random_forest_prediction"
        ]
    ],
    on="target_date",
    how="inner"
)

df = df.merge(
    tuned[
        [
            "target_date",
            "tuned_rf_prediction"
        ]
    ],
    on="target_date",
    how="inner"
)

# Verify that all actual values agree
assert np.allclose(
    df["actual_pm25"],
    ml.set_index("target_date")
      .loc[df["target_date"], "actual_pm25"].values
)

# 3. DEFINE MODELS

models = {
    "Persistence": "persistence_prediction",
    "3-Day Average": "rolling_3d_prediction",
    "7-Day Average": "rolling_7d_prediction",
    "Linear Regression": "linear_regression_prediction",
    "Original Random Forest": "random_forest_prediction",
    "Tuned Random Forest": "tuned_rf_prediction"
}

# 4. EVALUATE EACH POLLUTION CATEGORY

categories = {
    "All records": df,
    "Ordinary days (PM2.5 <= 250)": df[df["actual_pm25"] <= 250],
    "Extreme days (PM2.5 > 250)": df[df["actual_pm25"] > 250]
}

results = []

for category_name, subset in categories.items():

    print(f"\n========== {category_name} ==========")
    print("Records:", len(subset))

    for model_name, prediction_column in models.items():

        mae = mean_absolute_error(
            subset["actual_pm25"],
            subset[prediction_column]
        )

        rmse = np.sqrt(
            mean_squared_error(
                subset["actual_pm25"],
                subset[prediction_column]
            )
        )

        results.append({
            "Category": category_name,
            "Model": model_name,
            "MAE": mae,
            "RMSE": rmse,
            "Records": len(subset)
        })

        print(
            f"{model_name}: "
            f"MAE={mae:.3f}, RMSE={rmse:.3f}"
        )

# 5. SAVE COMPARISON

results_df = pd.DataFrame(results)

results_df.to_csv(
    "data/processed/pollution_level_model_comparison.csv",
    index=False
)

print("\nSaved:")
print("- pollution_level_model_comparison.csv")

print("\n========== COMPARISON COMPLETE ==========")