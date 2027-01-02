
import os
import requests
import pandas as pd

from datetime import date, timedelta
from dotenv import load_dotenv


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

LOCATION_ID = 5646

OUTPUT_PATH = "data/raw/plammoodu_weather_daily.csv"

DEFAULT_START_DATE = "2018-03-09"

END_DATE = (date.today() - timedelta(days=1)).isoformat()

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OPENAQ_API_KEY not found in .env file")


# --------------------------------------------------
# 2. GET LOCATION COORDINATES
# --------------------------------------------------

location_url = (
    f"https://api.openaq.org/v3/locations/{LOCATION_ID}"
)

headers = {
    "X-API-Key": api_key
}

print("\n========== AIRCAST WEATHER DOWNLOAD ==========")

location_response = requests.get(
    location_url,
    headers=headers,
    timeout=30
)

location_response.raise_for_status()

location_data = location_response.json()["results"][0]

coordinates = location_data["coordinates"]

latitude = coordinates["latitude"]
longitude = coordinates["longitude"]

print("Station:", location_data["name"])
print("Latitude:", latitude)
print("Longitude:", longitude)


# --------------------------------------------------
# 3. DETERMINE DATE RANGE
# --------------------------------------------------

if os.path.exists(OUTPUT_PATH):

    existing_df = pd.read_csv(OUTPUT_PATH)

    if not existing_df.empty and "date" in existing_df.columns:

        existing_df["date"] = pd.to_datetime(
            existing_df["date"],
            errors="coerce"
        )

        existing_df = existing_df.dropna(subset=["date"])

        if not existing_df.empty:
            start_date = existing_df["date"].min().date().isoformat()
        else:
            start_date = DEFAULT_START_DATE

    else:
        start_date = DEFAULT_START_DATE

else:
    existing_df = pd.DataFrame()
    start_date = DEFAULT_START_DATE


print("\nDownloading weather data...")
print("From:", start_date)
print("Until:", END_DATE)


# --------------------------------------------------
# 4. FETCH WEATHER DATA
# --------------------------------------------------

weather_url = (
    "https://archive-api.open-meteo.com/v1/archive"
)

params = {
    "latitude": latitude,
    "longitude": longitude,
    "start_date": start_date,
    "end_date": END_DATE,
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

weather_response = requests.get(
    weather_url,
    params=params,
    timeout=60
)

weather_response.raise_for_status()

weather_data = weather_response.json()

if "daily" not in weather_data or not weather_data["daily"].get("time"):
    raise ValueError("No weather observations returned by Open-Meteo.")


# --------------------------------------------------
# 5. CONVERT API RESPONSE
# --------------------------------------------------

new_df = pd.DataFrame(weather_data["daily"])

new_df = new_df.rename(
    columns={"time": "date"}
)

new_df["date"] = pd.to_datetime(new_df["date"])

print("\nNew API records downloaded:", len(new_df))


# --------------------------------------------------
# 6. MERGE WITH EXISTING DATA
# --------------------------------------------------

if not existing_df.empty:

    existing_df["date"] = pd.to_datetime(
        existing_df["date"]
    )

    combined_df = pd.concat(
        [existing_df, new_df],
        ignore_index=True
    )

    print("Existing records:", len(existing_df))

else:

    combined_df = new_df.copy()

    print("No existing weather CSV found.")


combined_df = combined_df.dropna(
    subset=["date"]
)

combined_df = combined_df.drop_duplicates(
    subset=["date"],
    keep="last"
)

combined_df = combined_df.sort_values(
    "date"
).reset_index(drop=True)


# --------------------------------------------------
# 7. SAVE UPDATED DATASET
# --------------------------------------------------

os.makedirs(
    os.path.dirname(OUTPUT_PATH),
    exist_ok=True
)

combined_df["date"] = (
    combined_df["date"].dt.strftime("%Y-%m-%d")
)

combined_df.to_csv(
    OUTPUT_PATH,
    index=False
)


# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\n========== WEATHER DOWNLOAD COMPLETE ==========")

print("New API records:", len(new_df))
print("Total daily records:", len(combined_df))

print("First date:", combined_df["date"].min())
print("Last date:", combined_df["date"].max())

print("Saved to:", OUTPUT_PATH)

print("\nLatest five records:")

print(
    combined_df.tail(5).to_string(index=False)
)

print("\n========== DOWNLOAD FINISHED ==========")
