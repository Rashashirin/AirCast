
import logging
import sys
from datetime import date, timedelta
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from database import get_connection


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "models" / "random_forest_original.joblib"

LOG_DIR = PROJECT_DIR / "logs"
LOG_FILE = LOG_DIR / "aircast_forecast.log"

LOCATION_ID = 1
MODEL_VERSION = "random_forest_original"

FEATURE_COLUMNS = [
    "pm25_lag_1",
    "pm25_lag_2",
    "pm25_lag_3",
    "pm25_lag_4",
    "pm25_lag_5",
    "pm25_lag_6",
    "pm25_lag_7",
    "pm25_rolling_mean_3d",
    "pm25_rolling_mean_7d",
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "pressure_msl_mean",
    "cloud_cover_mean",
    "wind_direction_sin",
    "wind_direction_cos",
    "target_month",
    "target_day_of_week",
    "target_day_of_year",
    "target_month_sin",
    "target_month_cos",
    "target_day_of_year_sin",
    "target_day_of_year_cos"
]

WEATHER_FEATURES = [
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "precipitation_sum",
    "wind_speed_10m_mean",
    "pressure_msl_mean",
    "cloud_cover_mean",
    "wind_direction_sin",
    "wind_direction_cos"
]


# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_FILE,
                encoding="utf-8"
            ),
            logging.StreamHandler(sys.stdout)
        ],
        force=True
    )


# --------------------------------------------------
# 3. LOAD LATEST PM2.5 OBSERVATIONS
# --------------------------------------------------

def load_pm25_observations(latest_date):
    start_date = latest_date - timedelta(days=6)

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    observation_date,
                    pm25
                FROM air_quality_observations
                WHERE location_id = %s
                  AND observation_date BETWEEN %s AND %s
                  AND pm25 IS NOT NULL
                ORDER BY observation_date;
            """, (
                LOCATION_ID,
                start_date,
                latest_date
            ))

            rows = cur.fetchall()

    pm25_df = pd.DataFrame(
        rows,
        columns=["date", "pm25"]
    )

    if pm25_df.empty:
        raise ValueError(
            "No PM2.5 observations found in the required date range."
        )

    pm25_df["date"] = pd.to_datetime(pm25_df["date"])
    pm25_df["pm25"] = pd.to_numeric(
        pm25_df["pm25"],
        errors="coerce"
    )

    return pm25_df, start_date


# --------------------------------------------------
# 4. LOAD WEATHER FOR LATEST PM2.5 DATE
# --------------------------------------------------

def load_latest_weather(latest_date):

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    temperature,
                    relative_humidity,
                    precipitation,
                    wind_speed,
                    wind_direction,
                    pressure,
                    cloud_cover
                FROM weather_observations
                WHERE location_id = %s
                  AND observation_date = %s;
            """, (
                LOCATION_ID,
                latest_date
            ))

            row = cur.fetchone()

    if row is None:
        raise ValueError(
            "No weather observation exists for the latest "
            "PM2.5 observation date."
        )

    weather_names = [
        "temperature",
        "relative_humidity",
        "precipitation",
        "wind_speed",
        "wind_direction",
        "pressure",
        "cloud_cover"
    ]

    weather = dict(zip(weather_names, row))

    for column in weather_names:
        weather[column] = pd.to_numeric(
            weather[column],
            errors="coerce"
        )

    missing = [
        column
        for column, value in weather.items()
        if pd.isna(value) or not np.isfinite(float(value))
    ]

    if missing:
        raise ValueError(
            "Incomplete weather observations: "
            + ", ".join(missing)
        )

    return weather


# --------------------------------------------------
# 5. CREATE COMPLETE DAILY PM2.5 CALENDAR
# --------------------------------------------------

def create_daily_calendar(pm25_df, start_date, latest_date):

    calendar = pd.DataFrame({
        "date": pd.date_range(
            start=start_date,
            end=latest_date,
            freq="D"
        )
    })

    df = calendar.merge(
        pm25_df,
        on="date",
        how="left"
    )

    df = df.sort_values("date").reset_index(drop=True)

    if df.empty or pd.isna(df.iloc[-1]["pm25"]):
        raise ValueError(
            "Latest calendar date has no valid PM2.5 observation."
        )

    return df


# --------------------------------------------------
# 6. CREATE PM2.5 LAG AND ROLLING FEATURES
# --------------------------------------------------

def create_pm25_features(df):

    features = {}

    pm25_series = df["pm25"]

    for lag in range(1, 8):

        value = pm25_series.iloc[-lag]

        features[f"pm25_lag_{lag}"] = (
            float(value) if pd.notna(value) else np.nan
        )

    features["pm25_rolling_mean_3d"] = (
        pm25_series.tail(3).mean()
        if pm25_series.tail(3).count() >= 2
        else np.nan
    )

    features["pm25_rolling_mean_7d"] = (
        pm25_series.tail(7).mean()
        if pm25_series.tail(7).count() >= 3
        else np.nan
    )

    return features


# --------------------------------------------------
# 7. CREATE WEATHER FEATURES
# --------------------------------------------------

def add_weather_features(features, weather):

    features["temperature_2m_mean"] = weather["temperature"]
    features["relative_humidity_2m_mean"] = weather["relative_humidity"]
    features["precipitation_sum"] = weather["precipitation"]
    features["wind_speed_10m_mean"] = weather["wind_speed"]
    features["pressure_msl_mean"] = weather["pressure"]
    features["cloud_cover_mean"] = weather["cloud_cover"]

    radians = np.deg2rad(weather["wind_direction"])

    features["wind_direction_sin"] = np.sin(radians)
    features["wind_direction_cos"] = np.cos(radians)

    return features


# --------------------------------------------------
# 8. CREATE TARGET-DATE CALENDAR FEATURES
# --------------------------------------------------

def add_calendar_features(features, target_date):

    features["target_month"] = target_date.month
    features["target_day_of_week"] = target_date.weekday()
    features["target_day_of_year"] = target_date.timetuple().tm_yday

    features["target_month_sin"] = np.sin(
        2 * np.pi * features["target_month"] / 12
    )

    features["target_month_cos"] = np.cos(
        2 * np.pi * features["target_month"] / 12
    )

    features["target_day_of_year_sin"] = np.sin(
        2 * np.pi * features["target_day_of_year"] / 365.25
    )

    features["target_day_of_year_cos"] = np.cos(
        2 * np.pi * features["target_day_of_year"] / 365.25
    )

    return features


# --------------------------------------------------
# 9. PREPARE MODEL INPUT
# --------------------------------------------------

def prepare_model_input(features):

    input_df = pd.DataFrame(
        [[features[column] for column in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )

    missing_features = input_df.columns[
        input_df.isna().any()
    ].tolist()

    logging.info(
        "Missing model input features: %s",
        len(missing_features)
    )

    if missing_features:
        logging.warning(
            "Features requiring model imputation: %s",
            ", ".join(missing_features)
        )

    if input_df.isna().all(axis=None):
        raise ValueError(
            "All model input features are missing."
        )

    missing_weather = [
        column
        for column in WEATHER_FEATURES
        if pd.isna(input_df.iloc[0][column])
    ]

    if missing_weather:
        raise ValueError(
            "Weather features are incomplete: "
            + ", ".join(missing_weather)
        )

    return input_df, missing_features


# --------------------------------------------------
# 10. SAVE FORECAST TO POSTGRESQL
# --------------------------------------------------

def save_forecast(prediction, target_date):

    with get_connection() as conn:
        with conn.cursor() as cur:

            # Serialize forecast writes for this location.
            cur.execute(
                "SELECT pg_advisory_xact_lock(%s, %s);",
                (LOCATION_ID, 1)
            )

            cur.execute("""
                SELECT forecast_id
                FROM forecasts
                WHERE location_id = %s
                  AND target_date = %s
                  AND model_version = %s
                ORDER BY generated_at DESC, forecast_id DESC
                LIMIT 1;
            """, (
                LOCATION_ID,
                target_date,
                MODEL_VERSION
            ))

            existing_forecast = cur.fetchone()

            if existing_forecast:

                forecast_id = existing_forecast[0]

                cur.execute("""
                    UPDATE forecasts
                    SET
                        generated_at = CURRENT_TIMESTAMP,
                        predicted_pm25 = %s
                    WHERE forecast_id = %s;
                """, (
                    prediction,
                    forecast_id
                ))

                save_status = "UPDATED"

            else:

                cur.execute("""
                    INSERT INTO forecasts (
                        location_id,
                        generated_at,
                        target_date,
                        predicted_pm25,
                        model_version
                    )
                    VALUES (
                        %s,
                        CURRENT_TIMESTAMP,
                        %s,
                        %s,
                        %s
                    )
                    RETURNING forecast_id;
                """, (
                    LOCATION_ID,
                    target_date,
                    prediction,
                    MODEL_VERSION
                ))

                forecast_id = cur.fetchone()[0]
                save_status = "INSERTED"

    return forecast_id, save_status


# --------------------------------------------------
# 11. MAIN FORECAST WORKFLOW
# --------------------------------------------------

def main():

    setup_logging()

    logging.info("=" * 55)
    logging.info("AIRCAST FORECAST GENERATOR STARTED")
    logging.info("=" * 55)

    # Find the latest valid PM2.5 observation date.

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT MAX(observation_date)
                FROM air_quality_observations
                WHERE location_id = %s
                  AND pm25 IS NOT NULL;
            """, (LOCATION_ID,))

            latest_date = cur.fetchone()[0]

    if latest_date is None:
        raise ValueError(
            "No PM2.5 observations found in the database."
        )

    today = date.today()

    if latest_date > today:
        raise ValueError(
            "Latest PM2.5 observation date is in the future."
        )

    target_date = latest_date + timedelta(days=1)

    logging.info("Latest PM2.5 observation date: %s", latest_date)
    logging.info("Forecast target date: %s", target_date)

    # Prevent forecasts for dates that have already passed.

    if target_date < today:
        raise ValueError(
            f"Latest available observation is {latest_date}. "
            f"Its forecast target date ({target_date}) has already "
            f"passed. Update the observations before forecasting."
        )

    if target_date == today:
        logging.warning(
            "Generating a forecast for today because the latest "
            "available observation is from yesterday."
        )

    else:
        logging.info(
            "Generating a next-day forecast."
        )

    # Load PM2.5 and weather observations independently.

    pm25_df, start_date = load_pm25_observations(
        latest_date
    )

    weather = load_latest_weather(
        latest_date
    )

    logging.info(
        "PM2.5 readings available in seven-day window: %s",
        pm25_df["pm25"].notna().sum()
    )

    # Create the daily calendar.

    df = create_daily_calendar(
        pm25_df,
        start_date,
        latest_date
    )

    latest_pm25 = float(df.iloc[-1]["pm25"])

    # Build all model features.

    features = create_pm25_features(df)

    features = add_weather_features(
        features,
        weather
    )

    features = add_calendar_features(
        features,
        target_date
    )

    input_df, missing_features = prepare_model_input(
        features
    )

    # Load the trained model.

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    logging.info("Loading Random Forest model: %s", MODEL_PATH)

    model = joblib.load(MODEL_PATH)

    # Generate prediction.

    prediction = float(model.predict(input_df)[0])

    if not np.isfinite(prediction):
        raise ValueError(
            "Model returned an invalid prediction."
        )

    logging.info("=" * 55)
    logging.info("FORECAST RESULT")
    logging.info("=" * 55)

    logging.info(
        "Latest actual PM2.5: %.2f ug/m3",
        latest_pm25
    )

    logging.info("Forecast target date: %s", target_date)

    logging.info(
        "Predicted PM2.5: %.2f ug/m3",
        prediction
    )

    logging.info(
        "Available input features: %s/24",
        24 - len(missing_features)
    )

    if missing_features:
        logging.warning(
            "Missing features are handled by the model's "
            "trained median imputer."
        )

    # Save forecast.

    logging.info("Saving forecast to PostgreSQL...")

    forecast_id, save_status = save_forecast(
        prediction,
        target_date
    )

    logging.info("=" * 55)
    logging.info("DATABASE SAVE RESULT")
    logging.info("=" * 55)

    logging.info("Status: %s", save_status)
    logging.info("Forecast ID: %s", forecast_id)
    logging.info("Target date: %s", target_date)
    logging.info("Saved prediction: %.2f ug/m3", prediction)
    logging.info("Model version: %s", MODEL_VERSION)

    logging.info("=" * 55)
    logging.info("AIRCAST FORECAST COMPLETED SUCCESSFULLY")
    logging.info("=" * 55)


# --------------------------------------------------
# 12. SCRIPT ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    try:
        main()

    except Exception:
        if not logging.getLogger().handlers:
            setup_logging()

        logging.exception(
            "AIRCAST FORECAST GENERATION FAILED"
        )

        sys.exit(1)
