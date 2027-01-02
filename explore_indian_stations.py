
import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAQ_API_KEY")

url = "https://api.openaq.org/v3/locations"

headers = {"X-API-Key": api_key}

params = {
    "iso": "IN",
    "parameters_id": 2,
    "limit": 1000,
    "page": 1
}

response = requests.get(
    url,
    headers=headers,
    params=params,
    timeout=30
)

response.raise_for_status()

locations = response.json().get("results", [])

cities = [
    "Bengaluru",
    "Kannur",
    "Kochi",
    "Kollam",
    "Thiruvananthapuram"
]

print("\nSHORTLISTED PM2.5 STATIONS")
print("=" * 65)

for location in locations:
    name = location.get("name", "")

    if any(city.lower() in name.lower() for city in cities):

        for sensor in location.get("sensors", []):
            if sensor.get("parameter", {}).get("id") == 2:

                first = location.get("datetimeFirst") or {}
                last = location.get("datetimeLast") or {}

                print(f"\nStation: {name}")
                print(f"Location ID: {location.get('id')}")
                print(f"Sensor ID: {sensor.get('id')}")
                print(f"First record: {first.get('local')}")
                print(f"Last record: {last.get('local')}")
                print("-" * 65)
