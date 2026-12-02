"""Actions the agent can take."""
import os
import requests
def calculator(numbers, operation):
    """Return the sum or product of a list of numbers."""
   
    if not numbers:
        raise ValueError("numbers cannot be empty")

    if operation == "add":
        return sum(numbers)

    if operation == "multiply":
        result = 1
        for number in numbers:
            result = result * number
        return result

    raise ValueError(f"unknown operation: {operation}")

def weather(city):
    """Return the forecast for a city (Open-Meteo)."""
    
    if os.getenv("SIMULATE_WEATHER_TIMEOUT") == "1":
        raise TimeoutError("simulated weather timeout")
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=15,
    )
    response.raise_for_status()

    results = response.json().get("results")
    if not results:
        raise ValueError(f"city not found: {city}")

    place = results[0]
    print(place["name"], place["latitude"], place["longitude"])
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "forecast_days": 3,
            "timezone": "auto",
        },
        timeout=15,
    )
    response.raise_for_status()
    return {"city": place["name"], "forecast": response.json()["daily"]}

def wiki(place):
    """Return a short summary of a place (Wikipedia)."""
    
    response = requests.get(
        f"https://en.wikipedia.org/api/rest_v1/page/summary/{place.replace(' ', '_')}",
        headers={"User-Agent": "trip-agent-student/1.0"},
        timeout=15,
    )
    if response.status_code == 404:
        raise ValueError(f"no Wikipedia page found for: {place}")
    response.raise_for_status()
    data = response.json()
    return {"title": data["title"], "summary": data["extract"]}