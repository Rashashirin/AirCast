
import os
import requests
import pandas as pd
from datetime import date, timedelta
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OpenAQ API key not found.")

headers = {
    "X-API-Key": api_key
}

sensor_id = 12235417

url = f"https://api.openaq.org/v3/sensors/{sensor_id}/days"

# Check the two most recently completed days
date_from = (date.today() - timedelta(days=2)).isoformat()
date_to = (date.today() - timedelta(days=1)).isoformat()

print("\n========== RECENT OPENAQ DATA CHECK ==========")
print("Checking from:", date_from)
print("Checking until:", date_to)

all_records = []
page = 1

while True:

    params = {
        "date_from": date_from,
        "date_to": date_to,
        "limit": 1000,
        "page": page
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        break

    all_records.extend(results)
    page += 1

if not all_records:

    print("\nNo recent observations are available yet.")

else:

    records = []

    for item in all_records:

        coverage = item.get("coverage") or {}

        records.append({
            "date": item["period"]["datetimeFrom"]["local"][:10],
            "pm25": item.get("value"),
            "coverage_percent": coverage.get("percentCoverage"),
            "observed_count": coverage.get("observedCount"),
            "expected_count": coverage.get("expectedCount")
        })

    df = pd.DataFrame(records)

    df["date"] = pd.to_datetime(df["date"])

    df = df.sort_values("date")

    print("\nRecent observations:")
    print(df.to_string(index=False))

    print("\nCoverage assessment:")

    for _, row in df.iterrows():

        coverage = row["coverage_percent"]

        if pd.notna(coverage) and coverage >= 75:
            status = "Meets cleaning threshold"
        else:
            status = "Below cleaning threshold"

        print(row["date"].date(), "-", status)

print("\n========== CHECK COMPLETE ==========")
