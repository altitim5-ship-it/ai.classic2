#!/usr/bin/env python3
import requests

def get_weather(lat: float, lon: float):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,cloud_cover,wind_speed_10m",
        "wind_speed_unit": "kmh"
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()

def main():
    try:
        lat_input = input("Latitude?: ").strip()
        lon_input = input("Longitude?: ").strip()

        lat = float(lat_input)
        lon = float(lon_input)

        if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
            print("Error: Invalid coordinates. Latitude must be between -90 and 90, and Longitude between -180 and 180.")
            return

        data = get_weather(lat, lon)
        current = data.get("current")

        if not current:
            print("Error: Could not retrieve weather data for this location.")
            return

        temp = round(current.get("temperature_2m", 0))
        humidity = round(current.get("relative_humidity_2m", 0))
        cloud = round(current.get("cloud_cover", 0))
        wind = round(current.get("wind_speed_10m", 0))

        print("The current weather for this location is:")
        print(f"- temperature(C): {temp}")
        print(f"- humidity: {humidity}%")
        print(f"- cloud: {cloud}%")
        print(f"- wind: {wind}km/h")

    except ValueError:
        print("Error: Malformed coordinates. Please enter valid numeric values.")
    except requests.exceptions.RequestException as e:
        print(f"Error: Network or API issue ({e}).")
    except (KeyboardInterrupt, EOFError):
        print("\nProgram terminated by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
