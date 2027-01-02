
import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error


# --------------------------------------------------
# 1. LOAD TRAINING AND TESTING DATA
# --------------------------------------------------

train = pd.read_csv("data/processed/aircast_train.csv")
test = pd.read_csv("data/processed/aircast_test.csv")

excluded_columns = ["date", "target_date", "target_pm25"]

feature_columns = [
    col for col in train.columns
    if col not in excluded_columns
]

X_train = train[feature_columns]
y_train = train["target_pm25"]

X_test = test[feature_columns]
y_test = test["target_pm25"]

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Features:", len(feature_columns))


# --------------------------------------------------
# 2. CREATE ORIGINAL RANDOM FOREST PIPELINE
# --------------------------------------------------

original_rf = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestRegressor(
        n_estimators=300,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1
    ))
])


# --------------------------------------------------
# 3. TRAIN THE MODEL
# --------------------------------------------------

print("\nTraining Original Random Forest...")

original_rf.fit(X_train, y_train)

print("Training completed!")


# --------------------------------------------------
# 4. GENERATE TEST PREDICTIONS
# --------------------------------------------------

predictions = original_rf.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = mean_squared_error(y_test, predictions) ** 0.5

print("\n========== ORIGINAL RANDOM FOREST RESULTS ==========")
print("MAE:", round(mae, 3))
print("RMSE:", round(rmse, 3))


# --------------------------------------------------
# 5. SAVE THE TRAINED MODEL
# --------------------------------------------------

os.makedirs("models", exist_ok=True)

model_path = "models/random_forest_original.joblib"

joblib.dump(original_rf, model_path)

print("\nModel saved:", model_path)


# --------------------------------------------------
# 6. SAVE TEST PREDICTIONS
# --------------------------------------------------

output = pd.DataFrame({
    "date": test["date"],
    "actual_pm25": y_test,
    "predicted_pm25": predictions
})

if "target_date" in test.columns:
    output.insert(1, "target_date", test["target_date"])

output["absolute_error"] = (
    output["actual_pm25"] - output["predicted_pm25"]
).abs()

output_path = "data/processed/original_rf_saved_model_predictions.csv"

output.to_csv(output_path, index=False)

print("Predictions saved:", output_path)

print("\n========== MODEL PREPARATION COMPLETE ==========")
