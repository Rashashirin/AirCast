
import os
import requests
import pandas as pd
from datetime import date, timedelta
from dotenv import load_dotenv

# Load the OpenAQ API key
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

if not api_key:
    raise ValueError("OpenAQ API key not found.")

headers = {
    "X-API-Key": api_key
}

# Plammoodu PM2.5 sensor
sensor_id = 12235417

url = f"https://api.openaq.org/v3/sensors/{sensor_id}/days"

# Download data through yesterday
start_date = "2018-01-01"
end_date = (date.today() - timedelta(days=1)).isoformat()

all_records = []
page = 1

print("Downloading Plammoodu PM2.5 data...")
print("Date range:", start_date, "to", end_date)

while True:

    params = {
        "date_from": start_date,
        "date_to": end_date,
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

    print("Downloaded records:", len(all_records))

    page += 1

# Convert API response into a DataFrame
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

new_df = pd.DataFrame(records)

output_path = "data/raw/plammoodu_pm25_daily.csv"

# Preserve existing historical records
if os.path.exists(output_path):

    old_df = pd.read_csv(output_path)

    print("\nExisting CSV records:", len(old_df))

    df = pd.concat(
        [old_df, new_df],
        ignore_index=True
    )

else:
    df = new_df

# Prepare the combined dataset
if df.empty:
    raise ValueError(
        "No PM2.5 records available. Existing CSV was not updated."
    )

df["date"] = pd.to_datetime(df["date"])

# Remove duplicate dates and sort chronologically
df = df.drop_duplicates(
    subset="date",
    keep="last"
)

df = df.sort_values("date").reset_index(drop=True)

# Create a separate capped coverage column
df["coverage_capped"] = df["coverage_percent"].clip(upper=100)

# Create output folder if it doesn't exist
os.makedirs("data/raw", exist_ok=True)

# Save the updated dataset
df.to_csv(output_path, index=False)

print("\nDOWNLOAD COMPLETE!")
print("New API records downloaded:", len(new_df))
print("Total daily records:", len(df))
print("First date:", df["date"].min().date())
print("Last date:", df["date"].max().date())
print("Saved to:", output_path)

print("\nLatest five records:")
print(df.tail().to_string(index=False))
