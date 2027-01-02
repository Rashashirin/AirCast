import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error

print("\n========== AIRCAST RANDOM FOREST VALIDATION ==========")

# 1. LOAD TRAINING DATA ONLY

train_df = pd.read_csv("data/processed/aircast_train.csv")
train_df = train_df.sort_values("date").reset_index(drop=True)

excluded_columns = [
    "date",
    "target_date",
    "target_pm25"
]

feature_columns = [
    col for col in train_df.columns
    if col not in excluded_columns
]

X = train_df[feature_columns]
y = train_df["target_pm25"]

print("\nTraining records:", len(train_df))
print("Input features:", len(feature_columns))

# 2. DEFINE FIVE CHRONOLOGICAL FOLDS

tscv = TimeSeriesSplit(n_splits=5)

# 3. DEFINE RANDOM FOREST CONFIGURATIONS

configurations = [
    {
        "name": "RF_1",
        "n_estimators": 300,
        "max_features": 1.0,
        "min_samples_leaf": 2
    },
    {
        "name": "RF_2",
        "n_estimators": 300,
        "max_features": 0.8,
        "min_samples_leaf": 3
    },
    {
        "name": "RF_3",
        "n_estimators": 500,
        "max_features": 0.8,
        "min_samples_leaf": 5
    },
    {
        "name": "RF_4",
        "n_estimators": 300,
        "max_features": 0.6,
        "min_samples_leaf": 2
    }
]

# 4. RUN CROSS-VALIDATION

fold_results = []

for config in configurations:

    print(f"\nEvaluating {config['name']}...")
    print(
        "Trees:", config["n_estimators"],
        "| Max features:", config["max_features"],
        "| Minimum leaf size:", config["min_samples_leaf"]
    )

    fold_number = 1

    for train_indices, val_indices in tscv.split(X):

        X_train_fold = X.iloc[train_indices]
        X_val_fold = X.iloc[val_indices]

        y_train_fold = y.iloc[train_indices]
        y_val_fold = y.iloc[val_indices]

        model = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("model", RandomForestRegressor(
                n_estimators=config["n_estimators"],
                max_features=config["max_features"],
                min_samples_leaf=config["min_samples_leaf"],
                random_state=42,
                n_jobs=-1
            ))
        ])

        model.fit(X_train_fold, y_train_fold)

        predictions = model.predict(X_val_fold)

        mae = mean_absolute_error(y_val_fold, predictions)

        rmse = np.sqrt(
            mean_squared_error(y_val_fold, predictions)
        )

        fold_results.append({
            "Configuration": config["name"],
            "Fold": fold_number,
            "Training records": len(train_indices),
            "Validation records": len(val_indices),
            "MAE": mae,
            "RMSE": rmse
        })

        print(
            f"Fold {fold_number} | "
            f"MAE: {mae:.3f} | RMSE: {rmse:.3f}"
        )

        fold_number += 1

# 5. SAVE INDIVIDUAL FOLD RESULTS

fold_df = pd.DataFrame(fold_results)

fold_df.to_csv(
    "data/processed/random_forest_cv_folds.csv",
    index=False
)

# 6. CALCULATE AVERAGE PERFORMANCE

summary_df = (
    fold_df.groupby("Configuration")
    .agg(
        Mean_MAE=("MAE", "mean"),
        Mean_RMSE=("RMSE", "mean"),
        MAE_Std=("MAE", "std"),
        RMSE_Std=("RMSE", "std")
    )
    .reset_index()
)

summary_df = summary_df.sort_values("Mean_MAE")

print("\n========== CROSS-VALIDATION SUMMARY ==========")

print(
    summary_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.3f}"
    )
)

summary_df.to_csv(
    "data/processed/random_forest_cv_results.csv",
    index=False
)

print("\nSaved:")
print("- random_forest_cv_folds.csv")
print("- random_forest_cv_results.csv")

print("\n========== VALIDATION COMPLETE ==========")