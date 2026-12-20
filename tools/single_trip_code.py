import os
import requests
from dotenv import load_dotenv
load_dotenv() 

API_KEY = os.getenv("AVIATIONSTACK_API_KEY")

def search_flights(query):
    url = "http://api.aviationstack.com/v1/flights"
    params = {
        "access_key": API_KEY,
        "limit": 5 # 5 flight results will be returned
    }
    response = requests.get(url, params=params)
    data = response.json()

    flights = []

    # if 'data' is not empty, then we are taking each flight
    if "data" in data:
        for flight in data["data"][ : 5]:
            airline = flight.get("airline", {}).get("name", "Unknown")
            departure = flight.get("departure", {}).get("airport", "Unknown")
            arrival = flight.get("arrival", {}).get("airport", "Unknown")
            status = flight.get("flight_status", "Unknown")

            flights.append(f"Airline: {airline}\nDeparture: {departure}\nArrival: {arrival}\nStatus: {status}\n")
        return "\n\n".join(flights)
    
    else:
        return "No flights found."

