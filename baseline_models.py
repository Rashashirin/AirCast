
import pandas as pd
import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error
)

print("\n========== AIRCAST BASELINE MODELS ==========")

# 1. Load the training and testing datasets
train_df = pd.read_csv(
    "data/processed/aircast_train.csv"
)

test_df = pd.read_csv(
    "data/processed/aircast_test.csv"
)

print("\n1. DATASET INFORMATION")
print("Training records:", len(train_df))
print("Testing records:", len(test_df))

# 2. Actual values from the test dataset
actual = test_df["target_pm25"]

# 3. BASELINE A: PERSISTENCE MODEL
# Predict tomorrow using today's PM2.5.

persistence_predictions = test_df["pm25_lag_1"]

# 4. BASELINE B: ROLLING AVERAGE MODELS
# Average the available readings from the latest
# 3 and 7 calendar days.
#
# lag_1 = today
# lag_2 = yesterday
# lag_3 = two days ago
# etc.

three_day_columns = [
    "pm25_lag_1",
    "pm25_lag_2",
    "pm25_lag_3"
]

seven_day_columns = [
    "pm25_lag_1",
    "pm25_lag_2",
    "pm25_lag_3",
    "pm25_lag_4",
    "pm25_lag_5",
    "pm25_lag_6",
    "pm25_lag_7"
]

three_day_predictions = test_df[
    three_day_columns
].mean(axis=1)

seven_day_predictions = test_df[
    seven_day_columns
].mean(axis=1)

# 5. EVALUATION FUNCTION

def evaluate_model(name, actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    print(f"\n{name}")
    print("MAE:", round(mae, 3))
    print("RMSE:", round(rmse, 3))

    return {
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "Records evaluated": len(actual)
    }


# 6. EVALUATE ALL BASELINES

results = []

results.append(
    evaluate_model(
        "Persistence",
        actual,
        persistence_predictions
    )
)

results.append(
    evaluate_model(
        "3-Day Rolling Average",
        actual,
        three_day_predictions
    )
)

results.append(
    evaluate_model(
        "7-Day Rolling Average",
        actual,
        seven_day_predictions
    )
)

# 7. CREATE COMPARISON TABLE

results_df = pd.DataFrame(results)

print("\n========== BASELINE COMPARISON ==========")
print(
    results_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.3f}"
    )
)

# 8. SAVE PREDICTIONS

predictions_df = pd.DataFrame({
    "date": test_df["date"],
    "target_date": test_df["target_date"],
    "actual_pm25": actual,
    "persistence_prediction": persistence_predictions,
    "rolling_3d_prediction": three_day_predictions,
    "rolling_7d_prediction": seven_day_predictions
})

predictions_df.to_csv(
    "data/processed/baseline_predictions.csv",
    index=False
)

results_df.to_csv(
    "data/processed/baseline_results.csv",
    index=False
)

print("\nSaved baseline predictions and evaluation results.")

print("\n========== BASELINE EVALUATION COMPLETE ==========")
