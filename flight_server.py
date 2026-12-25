
import os
import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load the API token from the .env file
load_dotenv()

# Create our MCP server
mcp = FastMCP("Flight Search Server")


# Create a tool that searches for flights using Duffel
@mcp.tool()
def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    passengers: int = 1
) -> list:
    """
    Search for flight offers using Duffel.

    origin and destination must be IATA airport codes,
    such as AMM and LHR.
    departure_date must use YYYY-MM-DD format.
    """

    # Get the Duffel API token
    token = os.getenv("DUFFEL_ACCESS_TOKEN")

    if not token:
        raise ValueError("Duffel API token not found in .env file.")

    if passengers < 1:
        raise ValueError("Passenger count must be at least 1.")

    # Duffel API endpoint
    url = "https://api.duffel.com/air/offer_requests"

    # API request headers
    headers = {
        "Authorization": f"Bearer {token}",
        "Duffel-Version": "v2",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Flight search details
    payload = {
        "data": {
            "slices": [
                {
                    "origin": origin.upper(),
                    "destination": destination.upper(),
                    "departure_date": departure_date
                }
            ],
            "passengers": [
                {"type": "adult"}
                for _ in range(passengers)
            ],
            "cabin_class": "economy"
        }
    }

    # Send the request to Duffel
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    # Raise an error if Duffel rejects the request
    response.raise_for_status()

    # Read the returned flight data
    data = response.json()

    offers = data.get("data", {}).get("offers", [])

    if not offers:
        return []

    # Extract only the information we need
    results = []

    for offer in offers:

        slices = offer.get("slices", [])
        first_slice = slices[0] if slices else {}

        segments = first_slice.get("segments", [])

        flight = {
            "airline": offer.get("owner", {}).get("name"),
            "price": offer.get("total_amount"),
            "currency": offer.get("total_currency"),
            "duration": first_slice.get("duration"),
            "stops": max(len(segments) - 1, 0),
            "segments": []
        }

        for segment in segments:
            flight["segments"].append({
                "from": segment.get("origin", {}).get("iata_code"),
                "to": segment.get("destination", {}).get("iata_code"),
                "departure": segment.get("departing_at"),
                "arrival": segment.get("arriving_at"),
                "flight_number": segment.get(
                    "marketing_carrier_flight_number"
                )
            })

        results.append(flight)

    return results


# Start the MCP server
if __name__ == "__main__":
    mcp.run()
