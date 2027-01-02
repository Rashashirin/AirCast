
import requests
import pandas as pd
from datetime import date, timedelta


# --------------------------------------------------
# 1. LOCATION AND DATE CONFIGURATION
# --------------------------------------------------

latitude = 8.5149093
longitude = 76.9435879

today = date.today()
start_date = today - timedelta(days=7)
end_date = today - timedelta(days=1)


# --------------------------------------------------
# 2. OPEN-METEO API CONFIGURATION
# --------------------------------------------------

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": latitude,
    "longitude": longitude,
    "start_date": start_date.isoformat(),
    "end_date": end_date.isoformat(),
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


# --------------------------------------------------
# 3. FETCH WEATHER DATA
# --------------------------------------------------

print("\n========== RECENT WEATHER CHECK ==========")

print("Location: Plammoodu, Thiruvananthapuram")
print("Checking from:", start_date)
print("Checking until:", end_date)

try:

    response = requests.get(
        url,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    if "daily" not in data or not data["daily"].get("time"):
        print("\nNo weather observations returned.")
        raise SystemExit(1)

    df = pd.DataFrame(data["daily"])

    df = df.rename(columns={"time": "date"})

    print("\nWeather observations:")
    print(df.to_string(index=False))

    print("\nMissing values:")
    print(df.isna().sum().to_string())

    print("\nLatest returned weather date:")
    print(df["date"].max())

    print("\nNumber of observations:", len(df))

    print("\n========== CHECK COMPLETE ==========")

except requests.exceptions.RequestException as error:

    print("\nWeather API request failed:")
    print(error)

    raise SystemExit(1)
