import os
import joblib
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error

print("\n========== AIRCAST FINAL RANDOM FOREST ==========")

# 1. LOAD TRAINING AND TESTING DATA

train_df = pd.read_csv("data/processed/aircast_train.csv")
test_df = pd.read_csv("data/processed/aircast_test.csv")

train_df = train_df.sort_values("date").reset_index(drop=True)
test_df = test_df.sort_values("date").reset_index(drop=True)

excluded_columns = [
    "date",
    "target_date",
    "target_pm25"
]

feature_columns = [
    col for col in train_df.columns
    if col not in excluded_columns
]

X_train = train_df[feature_columns]
X_test = test_df[feature_columns]

y_train = train_df["target_pm25"]
y_test = test_df["target_pm25"]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))
print("Input features:", len(feature_columns))

# 2. CREATE THE SELECTED RF_3 MODEL

final_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestRegressor(
        n_estimators=500,
        max_features=0.8,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    ))
])

# 3. TRAIN ON THE FULL TRAINING DATA

print("\nTraining tuned Random Forest...")

final_model.fit(X_train, y_train)

# 4. PREDICT THE TEST DATA

predictions = final_model.predict(X_test)

# 5. EVALUATE PERFORMANCE

mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

print("\n========== FINAL TEST PERFORMANCE ==========")
print("MAE:", round(mae, 3))
print("RMSE:", round(rmse, 3))
print("Records evaluated:", len(y_test))

# 6. SAVE PREDICTIONS

predictions_df = pd.DataFrame({
    "date": test_df["date"],
    "target_date": test_df["target_date"],
    "actual_pm25": y_test,
    "tuned_rf_prediction": predictions
})

predictions_df.to_csv(
    "data/processed/tuned_rf_predictions.csv",
    index=False
)

# 7. UPDATE COMPLETE MODEL COMPARISON

comparison_df = pd.read_csv(
    "data/processed/model_comparison.csv"
)

comparison_df = comparison_df[
    comparison_df["Model"] != "Tuned Random Forest (RF_3)"
]

tuned_result = pd.DataFrame([{
    "Model": "Tuned Random Forest (RF_3)",
    "MAE": mae,
    "RMSE": rmse,
    "Records evaluated": len(y_test)
}])

comparison_df = pd.concat(
    [comparison_df, tuned_result],
    ignore_index=True
)

comparison_df = comparison_df.sort_values("MAE")

comparison_df.to_csv(
    "data/processed/model_comparison.csv",
    index=False
)

# 8. SAVE THE TRAINED MODEL

os.makedirs("models", exist_ok=True)

joblib.dump(
    final_model,
    "models/random_forest_final.joblib"
)

print("\nSaved:")
print("- data/processed/tuned_rf_predictions.csv")
print("- data/processed/model_comparison.csv")
print("- models/random_forest_final.joblib")

print("\n========== FINAL RANDOM FOREST COMPLETE ==========")