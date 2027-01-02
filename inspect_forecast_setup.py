
import joblib
import pandas as pd
from datetime import date
from pathlib import Path

from database import get_connection


# --------------------------------------------------
# 1. INSPECT SAVED MODEL
# --------------------------------------------------

model_path = Path("models/random_forest_original.joblib")

print("\n========== MODEL INFORMATION ==========")

model = joblib.load(model_path)

print("Model loaded successfully!")
print("Model type:", type(model).__name__)

if hasattr(model, "n_features_in_"):
    print("Expected number of features:", model.n_features_in_)

if hasattr(model, "feature_names_in_"):
    print("\nFeatures expected by the model:")
    for feature in model.feature_names_in_:
        print("-", feature)

if hasattr(model, "named_steps"):
    print("\nPipeline steps:")
    for name, step in model.named_steps.items():
        print("-", name, ":", type(step).__name__)


# --------------------------------------------------
# 2. INSPECT TRAINING FEATURES
# --------------------------------------------------

feature_path = Path("data/processed/aircast_features.csv")

print("\n========== TRAINING DATA INFORMATION ==========")

if feature_path.exists():

    feature_df = pd.read_csv(feature_path)

    input_features = [
        column for column in feature_df.columns
        if column not in ["date", "target_pm25"]
    ]

    print("Training dataset shape:", feature_df.shape)
    print("Number of input features:", len(input_features))

    print("\nInput feature names:")
    for feature in input_features:
        print("-", feature)

else:
    print("Training feature dataset not found!")


# --------------------------------------------------
# 3. CHECK LATEST DATABASE OBSERVATION
# --------------------------------------------------

print("\n========== DATABASE FRESHNESS ==========")

with get_connection() as conn:
    with conn.cursor() as cur:

        cur.execute("""
            SELECT
                a.observation_date,
                a.pm25,
                w.temperature,
                w.relative_humidity,
                w.precipitation,
                w.wind_speed,
                w.wind_direction,
                w.pressure,
                w.cloud_cover

            FROM air_quality_observations a

            JOIN weather_observations w
                ON a.location_id = w.location_id
                AND a.observation_date = w.observation_date

            ORDER BY a.observation_date DESC

            LIMIT 1;
        """)

        latest = cur.fetchone()

if latest:

    latest_date = latest[0]
    days_old = (date.today() - latest_date).days

    print("Latest observation date:", latest_date)
    print("Latest PM2.5:", latest[1], "µg/m³")
    print("Latest temperature:", latest[2], "°C")
    print("Latest humidity:", latest[3], "%")
    print("Days since latest observation:", days_old)

else:
    print("No joined observations found in database.")

print("\n========== INSPECTION COMPLETE ==========")
