#!/usr/bin/env python3
import requests

def get_coordinates(location: str):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": location,
        "count": 1,
        "language": "en",
        "format": "json"
    }
    response = requests.get(geo_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    results = data.get("results")
    if not results:
        return None
    return results[0]

def get_weather(lat: float, lon: float):
    weather_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m",
        "wind_speed_unit": "kmh"
    }
    response = requests.get(weather_url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

def main():
    try:
        location = input("Location?: ").strip()
        if not location:
            print("Error: Location name cannot be empty.")
            return

        place = get_coordinates(location)
        if not place:
            print(f"Error: Could not find location '{location}'.")
            return

        lat = place["latitude"]
        lon = place["longitude"]
        resolved_name = place.get("name", location)

        weather_data = get_weather(lat, lon)
        current = weather_data.get("current")

        if not current:
            print(f"Error: Weather data unavailable for '{resolved_name}'.")
            return

        temp = round(current.get("temperature_2m", 0))
        humidity = round(current.get("relative_humidity_2m", 0))
        cloud = round(current.get("cloud_cover", 0))
        wind = round(current.get("wind_speed_10m", 0))

        print(f"The current weather in {resolved_name} is:")
        print(f"- temperature(C): {temp}")
        print(f"- humidity: {humidity}%")
        print(f"- cloud: {cloud}%")
        print(f"- wind: {wind}km/h")

    except requests.exceptions.RequestException as e:
        print(f"Error: Network or API failure ({e}).")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
