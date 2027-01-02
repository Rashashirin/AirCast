
import os
import sys
import time
import logging
import requests
import pandas as pd

from pathlib import Path
from datetime import date, timedelta
from dotenv import load_dotenv

from database import get_connection


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

load_dotenv()

API_KEY = os.getenv("OPENAQ_API_KEY")

SENSOR_ID = 12235417
LOCATION_ID = 1

LATITUDE = 8.5149093
LONGITUDE = 76.9435879

MAX_RETRIES = 3

END_DATE = date.today() - timedelta(days=1)
START_DATE = END_DATE - timedelta(days=13)

LOG_DIRECTORY = Path("logs")
LOG_DIRECTORY.mkdir(exist_ok=True)

LOG_FILE = LOG_DIRECTORY / "aircast_update.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("AirCastUpdater")


# --------------------------------------------------
# 2. API REQUEST WITH RETRIES
# --------------------------------------------------

def request_with_retries(url, params, headers=None, timeout=30):

    for attempt in range(1, MAX_RETRIES + 1):

        try:

            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=timeout
            )

            response.raise_for_status()

            return response

        except requests.HTTPError as error:

            status_code = error.response.status_code

            # Do not retry permanent client errors.
            if 400 <= status_code < 500 and status_code != 429:
                raise

            if attempt == MAX_RETRIES:
                raise

            logger.warning(
                "HTTP error %s. Attempt %s/%s failed. Retrying...",
                status_code,
                attempt,
                MAX_RETRIES
            )

        except requests.RequestException as error:

            if attempt == MAX_RETRIES:
                raise

            logger.warning(
                "Request failed: %s. Attempt %s/%s. Retrying...",
                error,
                attempt,
                MAX_RETRIES
            )

        time.sleep(2 ** attempt)


# --------------------------------------------------
# 3. DOWNLOAD OPENAQ PM2.5 DATA
# --------------------------------------------------

def download_pm25_data():

    if not API_KEY:
        raise ValueError("OpenAQ API key not found in .env")

    logger.info("Downloading OpenAQ PM2.5 observations...")

    url = f"https://api.openaq.org/v3/sensors/{SENSOR_ID}/days"

    headers = {
        "X-API-Key": API_KEY
    }

    all_records = []
    page = 1

    while True:

        params = {
            "date_from": START_DATE.isoformat(),
            "date_to": END_DATE.isoformat(),
            "limit": 1000,
            "page": page
        }

        response = request_with_retries(
            url,
            params,
            headers=headers,
            timeout=30
        )

        results = response.json().get("results", [])

        if not isinstance(results, list):
            raise ValueError("Unexpected OpenAQ response format.")

        if not results:
            break

        all_records.extend(results)
        page += 1

    pm25_records = []

    for item in all_records:

        coverage = item.get("coverage") or {}

        pm25_value = item.get("value")
        coverage_percent = coverage.get("percentCoverage")

        if pm25_value is None or coverage_percent is None:
            continue

        pm25_value = float(pm25_value)
        coverage_percent = float(coverage_percent)

        if pm25_value < 0 or coverage_percent < 75:
            continue

        try:
            observation_date = (
                item["period"]["datetimeFrom"]["local"][:10]
            )
        except (KeyError, TypeError):
            logger.warning("Skipping record with invalid date.")
            continue

        pm25_records.append({
            "date": observation_date,
            "pm25": pm25_value,
            "coverage_percent": coverage_percent,
            "observed_count": coverage.get("observedCount"),
            "expected_count": coverage.get("expectedCount"),
            "coverage_capped": min(coverage_percent, 100)
        })

    columns = [
        "date",
        "pm25",
        "coverage_percent",
        "observed_count",
        "expected_count",
        "coverage_capped"
    ]

    pm25_df = pd.DataFrame(pm25_records, columns=columns)

    if not pm25_df.empty:

        pm25_df["date"] = pd.to_datetime(
            pm25_df["date"]
        ).dt.date

        pm25_df = (
            pm25_df.sort_values("date")
            .drop_duplicates(subset="date", keep="last")
            .reset_index(drop=True)
        )

    logger.info(
        "Valid PM2.5 observations downloaded: %s",
        len(pm25_df)
    )

    return pm25_df


# --------------------------------------------------
# 4. DOWNLOAD WEATHER DATA
# --------------------------------------------------

def download_weather_data():

    logger.info("Downloading Open-Meteo weather observations...")

    weather_url = "https://archive-api.open-meteo.com/v1/archive"

    weather_params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": START_DATE.isoformat(),
        "end_date": END_DATE.isoformat(),
        "daily": [
            "temperature_2m_mean",
            "relative_humidity_2m_mean",
            "precipitation_sum",
            "wind_speed_10m_mean",
            "wind_direction_10m_dominant",
            "pressure_msl_mean",
            "cloud_cover_mean"
        ],
        "timezone": "Asia/Kolkata",
        "wind_speed_unit": "kmh"
    }

    response = request_with_retries(
        weather_url,
        weather_params,
        timeout=60
    )

    weather_data = response.json()

    daily_data = weather_data.get("daily")

    if not isinstance(daily_data, dict) or "time" not in daily_data:
        raise ValueError("Unexpected Open-Meteo response format.")

    weather_df = pd.DataFrame(daily_data)

    weather_df = weather_df.rename(
        columns={"time": "date"}
    )

    weather_df["date"] = pd.to_datetime(
        weather_df["date"]
    ).dt.date

    logger.info(
        "Weather observations downloaded: %s",
        len(weather_df)
    )

    return weather_df


# --------------------------------------------------
# 5. UPDATE PM2.5 DATABASE TABLE
# --------------------------------------------------

def update_pm25_database(pm25_df):

    if pm25_df.empty:
        logger.warning("No valid PM2.5 observations to update.")
        return

    logger.info("Updating PM2.5 database records...")

    pm25_values = []

    for _, row in pm25_df.iterrows():

        pm25_values.append((
            LOCATION_ID,
            row["date"],
            float(row["pm25"]),
            "OpenAQ",
            float(row["coverage_percent"]),
            int(row["observed_count"])
            if pd.notna(row["observed_count"]) else None,
            int(row["expected_count"])
            if pd.notna(row["expected_count"]) else None,
            float(row["coverage_capped"]),
            float(row["pm25"]) > 250
        ))

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.executemany("""
                INSERT INTO air_quality_observations (
                    location_id,
                    observation_date,
                    pm25,
                    source,
                    coverage_percent,
                    observed_count,
                    expected_count,
                    coverage_capped,
                    pm25_review_flag
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)

                ON CONFLICT (location_id, observation_date)

                DO UPDATE SET
                    pm25 = EXCLUDED.pm25,
                    source = EXCLUDED.source,
                    coverage_percent = EXCLUDED.coverage_percent,
                    observed_count = EXCLUDED.observed_count,
                    expected_count = EXCLUDED.expected_count,
                    coverage_capped = EXCLUDED.coverage_capped,
                    pm25_review_flag = EXCLUDED.pm25_review_flag;
            """, pm25_values)

    logger.info(
        "PM2.5 database update completed. Records processed: %s",
        len(pm25_values)
    )


# --------------------------------------------------
# 6. UPDATE WEATHER DATABASE TABLE
# --------------------------------------------------

def update_weather_database(weather_df):

    if weather_df.empty:
        logger.warning("No weather observations to update.")
        return

    weather_columns = [
        "temperature_2m_mean",
        "relative_humidity_2m_mean",
        "precipitation_sum",
        "wind_speed_10m_mean",
        "wind_direction_10m_dominant",
        "pressure_msl_mean",
        "cloud_cover_mean"
    ]

    weather_df = weather_df.dropna(
        subset=weather_columns
    ).copy()

    if weather_df.empty:
        logger.warning(
            "No complete weather records available to update."
        )
        return

    logger.info("Updating weather database records...")

    weather_values = []

    for _, row in weather_df.iterrows():

        weather_values.append((
            LOCATION_ID,
            row["date"],
            float(row["temperature_2m_mean"]),
            float(row["relative_humidity_2m_mean"]),
            float(row["precipitation_sum"]),
            float(row["wind_speed_10m_mean"]),
            float(row["wind_direction_10m_dominant"]),
            float(row["pressure_msl_mean"]),
            float(row["cloud_cover_mean"])
        ))

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.executemany("""
                INSERT INTO weather_observations (
                    location_id,
                    observation_date,
                    temperature,
                    relative_humidity,
                    precipitation,
                    wind_speed,
                    wind_direction,
                    pressure,
                    cloud_cover
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)

                ON CONFLICT (location_id, observation_date)

                DO UPDATE SET
                    temperature = EXCLUDED.temperature,
                    relative_humidity = EXCLUDED.relative_humidity,
                    precipitation = EXCLUDED.precipitation,
                    wind_speed = EXCLUDED.wind_speed,
                    wind_direction = EXCLUDED.wind_direction,
                    pressure = EXCLUDED.pressure,
                    cloud_cover = EXCLUDED.cloud_cover;
            """, weather_values)

    logger.info(
        "Weather database update completed. Records processed: %s",
        len(weather_values)
    )


# --------------------------------------------------
# 7. VERIFY DATABASE UPDATES
# --------------------------------------------------

def verify_database():

    logger.info("Verifying database observations...")

    with get_connection() as conn:

        with conn.cursor() as cur:

            cur.execute("""
                SELECT COUNT(*), MAX(observation_date)
                FROM air_quality_observations
                WHERE location_id = %s;
            """, (LOCATION_ID,))

            pm25_count, pm25_latest = cur.fetchone()

            cur.execute("""
                SELECT COUNT(*), MAX(observation_date)
                FROM weather_observations
                WHERE location_id = %s;
            """, (LOCATION_ID,))

            weather_count, weather_latest = cur.fetchone()

    logger.info(
        "PM2.5 database: %s records | Latest date: %s",
        pm25_count,
        pm25_latest
    )

    logger.info(
        "Weather database: %s records | Latest date: %s",
        weather_count,
        weather_latest
    )


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

def main():

    logger.info("========== AIRCAST DATABASE UPDATER ==========")

    logger.info("Updating from: %s", START_DATE)
    logger.info("Updating until: %s", END_DATE)

    failures = []

    # OpenAQ download and database update.

    try:

        pm25_df = download_pm25_data()
        update_pm25_database(pm25_df)

    except Exception as error:

        logger.exception("OpenAQ update failed: %s", error)
        failures.append("OpenAQ")

    # Open-Meteo download and database update.

    try:

        weather_df = download_weather_data()
        update_weather_database(weather_df)

    except Exception as error:

        logger.exception("Weather update failed: %s", error)
        failures.append("Weather")

    # Verify database independently of source failures.

    try:

        verify_database()

    except Exception as error:

        logger.exception("Database verification failed: %s", error)
        failures.append("Database verification")

    # Final status.

    if failures:

        logger.error(
            "AIRCAST UPDATE FAILED. Issues: %s",
            ", ".join(failures)
        )

        return 1

    logger.info("========== DATABASE UPDATE COMPLETE ==========")

    return 0


if __name__ == "__main__":
    sys.exit(main())
