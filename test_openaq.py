
import os
import requests
from dotenv import load_dotenv

# Load our private API key from .env
load_dotenv()

api_key = os.getenv("OPENAQ_API_KEY")

# Check whether the API key exists
if not api_key:
    print("API key not found. Check your .env file.")
else:
    url = "https://api.openaq.org/v3/parameters/2"

    headers = {
        "X-API-Key": api_key
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()
        parameter = data["results"][0]

        print("AirCast connected to OpenAQ successfully!")
        print("Parameter:", parameter["name"])
        print("Unit:", parameter["units"])

    except requests.exceptions.HTTPError:
        print("API request failed:", response.status_code)
        print(response.text[:300])

    except requests.exceptions.RequestException as error:
        print("Connection error:", error)
