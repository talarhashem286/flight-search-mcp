import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("DUFFEL_ACCESS_TOKEN")

url = "https://api.duffel.com/air/offer_requests"

headers = {
    "Authorization": f"Bearer {token}",
    "Duffel-Version": "v2",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

payload = {
    "data": {
        "slices": [
            {
                "origin": "AMM",
                "destination": "LHR",
                "departure_date": "2027-03-15"
            }
        ],
        "passengers": [
            {"type": "adult"}
        ],
        "cabin_class": "economy"
    }
}

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)

print("Status:", response.status_code)
print(response.text)
