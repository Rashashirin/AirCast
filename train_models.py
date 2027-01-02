import pandas as pd
import numpy as np

from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

print("\n========== AIRCAST MACHINE LEARNING MODELS ==========")

# 1. LOAD DATASETS

train_df = pd.read_csv("data/processed/aircast_train.csv")
test_df = pd.read_csv("data/processed/aircast_test.csv")

print("\n1. DATASET INFORMATION")
print("Training records:", len(train_df))
print("Testing records:", len(test_df))

# 2. SELECT INPUT FEATURES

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

print("\nNumber of input features:", len(feature_columns))

# 3. DEFINE MODELS

linear_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
    ("model", LinearRegression())
])

random_forest_model = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("model", RandomForestRegressor(
        n_estimators=300,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1
    ))
])

models = {
    "Linear Regression": linear_model,
    "Random Forest": random_forest_model
}

# 4. TRAIN AND EVALUATE

results = []
predictions = {}

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    predicted = model.predict(X_test)

    mae = mean_absolute_error(y_test, predicted)
    rmse = np.sqrt(mean_squared_error(y_test, predicted))

    print(f"{name} MAE: {mae:.3f}")
    print(f"{name} RMSE: {rmse:.3f}")

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "Records evaluated": len(y_test)
    })

    predictions[name] = predicted

# 5. CREATE RESULTS TABLE

results_df = pd.DataFrame(results)

print("\n========== MACHINE LEARNING COMPARISON ==========")
print(
    results_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.3f}"
    )
)

# 6. SAVE PREDICTIONS

predictions_df = pd.DataFrame({
    "date": test_df["date"],
    "target_date": (
        test_df["target_date"]
        if "target_date" in test_df.columns
        else pd.to_datetime(test_df["date"]) + pd.Timedelta(days=1)
    ),
    "actual_pm25": y_test,
    "linear_regression_prediction": predictions["Linear Regression"],
    "random_forest_prediction": predictions["Random Forest"]
})

predictions_df.to_csv(
    "data/processed/ml_predictions.csv",
    index=False
)

results_df.to_csv(
    "data/processed/ml_results.csv",
    index=False
)

# 7. COMBINE WITH BASELINE RESULTS

baseline_results = pd.read_csv(
    "data/processed/baseline_results.csv"
)

all_results = pd.concat(
    [baseline_results, results_df],
    ignore_index=True
)

all_results = all_results.sort_values("MAE")

all_results.to_csv(
    "data/processed/model_comparison.csv",
    index=False
)

print("\n========== COMPLETE MODEL COMPARISON ==========")
print(
    all_results.to_string(
        index=False,
        float_format=lambda x: f"{x:.3f}"
    )
)

print("\nSaved:")
print("- ml_predictions.csv")
print("- ml_results.csv")
print("- model_comparison.csv")

print("\n========== MACHINE LEARNING TRAINING COMPLETE ==========")