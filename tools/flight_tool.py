import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")
URL = "http://api.aviationstack.com/v1/flights"  # the free plan supports http only

def search_flights(origin_iata, destination_iata):
    """Return up to 5 flights between two airports, given their IATA codes."""
    if not origin_iata or not destination_iata:
        return "No flights found: the route could not be worked out from the query."

    params = {
        "access_key": API_KEY,
        "dep_iata": origin_iata,
        "arr_iata": destination_iata,
        "limit": 5,
    }

    try:
        response = requests.get(URL, params=params, timeout=10)
        data = response.json()
    except (requests.RequestException, ValueError):
        return "Flight search failed. Please try again later."

    # The API reports problems (wrong key, plan limits) under an "error" key
    if "error" in data:
        return f"Flight search failed: {data['error'].get('message', 'unknown error')}"

    flights = []
    for flight in data.get("data", []):
        airline = (flight.get("airline") or {}).get("name", "Unknown")
        number = (flight.get("flight") or {}).get("iata", "Unknown")
        departure = (flight.get("departure") or {}).get("airport", "Unknown")
        arrival = (flight.get("arrival") or {}).get("airport", "Unknown")
        status = flight.get("flight_status", "Unknown")

        flights.append(
            f"Airline: {airline} ({number})\n"
            f"Departure: {departure}\n"
            f"Arrival: {arrival}\n"
            f"Status: {status}"
        )

    if not flights:
        return "No flights found for this route."
    return "\n\n".join(flights)