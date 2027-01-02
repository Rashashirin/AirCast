
import logging
import subprocess
import sys
from pathlib import Path
from datetime import date, timedelta

from database import get_connection


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
LOG_DIR = PROJECT_DIR / "logs"
LOG_FILE = LOG_DIR / "aircast_automation.log"

DATABASE_SCRIPT = "update_database.py"
FORECAST_SCRIPT = "generate_forecast.py"

LOCATION_ID = 1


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
# 3. RUN A PROJECT SCRIPT
# --------------------------------------------------

def run_script(script_name):
    script_path = PROJECT_DIR / script_name

    if not script_path.exists():
        logging.error("Script not found: %s", script_path)
        return False

    logging.info("Starting: %s", script_name)

    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=PROJECT_DIR,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False
        )

        if result.stdout:
            for line in result.stdout.splitlines():
                logging.info("%s", line)

        if result.stderr:
            for line in result.stderr.splitlines():
                logging.warning("%s", line)

        if result.returncode != 0:
            logging.error(
                "%s failed with exit code %s",
                script_name,
                result.returncode
            )
            return False

        logging.info("%s completed successfully.", script_name)
        return True

    except Exception:
        logging.exception(
            "Unexpected error while running %s",
            script_name
        )
        return False


# --------------------------------------------------
# 4. CHECK PM2.5 DATA FRESHNESS
# --------------------------------------------------

def check_data_freshness():

    logging.info("Checking PM2.5 observation freshness...")

    conn = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT MAX(observation_date)
            FROM air_quality_observations
            WHERE location_id = %s
            """,
            (LOCATION_ID,)
        )

        result = cur.fetchone()
        cur.close()

        latest_date = result[0] if result else None

        if latest_date is None:
            logging.warning(
                "No PM2.5 observations found in the database."
            )
            return False

        today = date.today()
        forecast_target_date = latest_date + timedelta(days=1)

        logging.info(
            "Latest PM2.5 observation date: %s",
            latest_date
        )

        logging.info(
            "Expected forecast target date: %s",
            forecast_target_date
        )

        if latest_date > today:
            logging.error(
                "Latest observation date is in the future: %s",
                latest_date
            )
            return False

        if forecast_target_date < today:
            logging.warning(
                "Forecast skipped: PM2.5 observations are stale."
            )

            logging.warning(
                "The latest observation is %s.",
                latest_date
            )

            logging.warning(
                "Waiting for fresh PM2.5 observations."
            )

            return False

        logging.info(
            "PM2.5 observations are fresh enough for forecasting."
        )

        return True

    except Exception:
        logging.exception(
            "Unable to check PM2.5 data freshness."
        )
        return None

    finally:
        if conn is not None:
            conn.close()


# --------------------------------------------------
# 5. MAIN AUTOMATION WORKFLOW
# --------------------------------------------------

def main():

    setup_logging()

    logging.info("=" * 55)
    logging.info("AIRCAST AUTOMATION STARTED")
    logging.info("=" * 55)

    # Stage 1: Update database
    logging.info("WORKFLOW STAGE: DATABASE UPDATE")

    success = run_script(DATABASE_SCRIPT)

    if not success:
        logging.error(
            "Automation stopped because database update failed."
        )
        logging.info("AIRCAST AUTOMATION FAILED")
        return 1

    # Stage 2: Check data freshness
    logging.info("WORKFLOW STAGE: DATA FRESHNESS CHECK")

    freshness = check_data_freshness()

    if freshness is None:
        logging.error(
            "Automation stopped because freshness check failed."
        )
        logging.info("AIRCAST AUTOMATION FAILED")
        return 1

    if freshness is False:
        logging.warning(
            "Next-day forecast was skipped because fresh "
            "PM2.5 observations are unavailable."
        )

        logging.info("=" * 55)
        logging.info(
            "AIRCAST AUTOMATION COMPLETED "
            "WITH FORECAST SKIPPED"
        )
        logging.info("=" * 55)

        return 0

    # Stage 3: Generate forecast
    logging.info("WORKFLOW STAGE: NEXT-DAY FORECAST")

    success = run_script(FORECAST_SCRIPT)

    if not success:
        logging.error(
            "Automation stopped because forecast generation failed."
        )
        logging.info("AIRCAST AUTOMATION FAILED")
        return 1

    logging.info("=" * 55)
    logging.info("AIRCAST AUTOMATION COMPLETED SUCCESSFULLY")
    logging.info("=" * 55)

    return 0


if __name__ == "__main__":
    sys.exit(main())
