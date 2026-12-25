import os
import requests
from dotenv import load_dotenv

# Load the token from .env
load_dotenv()

token = os.getenv("DUFFEL_ACCESS_TOKEN")

if not token:
    raise ValueError("Duffel API token not found!")

# Send a request to Duffel
response = requests.get(
    "https://api.duffel.com/air/airports",
    headers={
        "Authorization": f"Bearer {token}",
        "Duffel-Version": "v2",
        "Accept": "application/json"
    },
    params={"limit": 5}
)

print("Status code:", response.status_code)
print("Response:")
print(response.text)
