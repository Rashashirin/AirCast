
import os
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAQ_API_KEY")
headers = {"X-API-Key": api_key}

stations = {
    "Bengaluru - BTM Layout": 12235361,
    "Bengaluru - Peenya": 12235370,
    "Bengaluru - Jayanagar": 12235267,
    "Thiruvananthapuram - Plammoodu": 12235417,
    "Thiruvananthapuram - Kariavattom": 12236173,
    "Kannur - Thavakkara": 12241390
}

for station_name, sensor_id in stations.items():

    print("\n" + "=" * 60)
    print(station_name)
    print("=" * 60)

    url = f"https://api.openaq.org/v3/sensors/{sensor_id}/days"

    all_records = []
    page = 1

    try:
        while True:

            params = {
                "date_from": "2018-01-01",
                "date_to": "2026-12-27",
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
            print("No records found.")
            continue

        records = []

        for item in all_records:

            records.append({
                "date": item["period"]["datetimeFrom"]["local"][:10],
                "pm25": item.get("value"),
                "coverage": (item.get("coverage") or {}).get("percentCoverage")
            })

        df = pd.DataFrame(records)

        df["date"] = pd.to_datetime(df["date"])
        df["coverage"] = pd.to_numeric(
            df["coverage"], errors="coerce"
        )

        df = df.drop_duplicates(subset="date").sort_values("date")

        # Keep only valid coverage values for coverage calculations
        valid_coverage = df["coverage"].dropna()

        # Cap coverage at 100% for completeness calculations
        capped_coverage = valid_coverage.clip(upper=100)

        # Calculate gaps between consecutive recorded days
        gaps = df["date"].diff().dt.days - 1
        longest_gap = gaps.max()
                # Find the five longest interruptions
        gap_table = pd.DataFrame({
            "previous_day": df["date"].shift(1),
            "next_day": df["date"],
            "missing_days": gaps
        })

        print("\nFive longest gaps:")

        print(
            gap_table.nlargest(5, "missing_days").to_string(index=False)
        )

        # Count records available in each calendar year
        print("\nRecords per year:")

        print(
            df.groupby(df["date"].dt.year).size().to_string()
        )

        print("Daily records:", len(df))
        print("First date:", df["date"].min().date())
        print("Last date:", df["date"].max().date())

        print(
            "Days with missing PM2.5 values:",
            df["pm25"].isna().sum()
        )

        print(
            "Days with missing coverage information:",
            df["coverage"].isna().sum()
        )

        print(
            "Average capped coverage:",
            round(capped_coverage.mean(), 2), "%"
        )

        print(
            "Days with at least 75% coverage:",
            (capped_coverage >= 75).sum()
        )

        print(
            "Days with at least 90% coverage:",
            (capped_coverage >= 90).sum()
        )

        print(
            "Days with 100% coverage:",
            (capped_coverage >= 100).sum()
        )

        print(
            "Days reported above 100% by API:",
            (valid_coverage > 100).sum()
        )

        print("Longest gap between recorded days:", longest_gap, "days")

    except requests.exceptions.RequestException as error:
        print("API request failed:", error)

    except (KeyError, TypeError, ValueError) as error:
        print("Data processing error:", error)

print("\nFINAL SENSOR COMPARISON COMPLETE")
