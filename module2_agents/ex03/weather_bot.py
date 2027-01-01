#!/usr/bin/env python3
import re
import requests

WEATHER_KEYWORDS = {
    "weather", "temperature", "temp", "humidity", "wind",
    "cloud", "clouds", "sky", "rain", "forecast", "climate", "hot", "cold"
}

def is_weather_question(text: str) -> bool:
    words = set(re.findall(r"[a-zA-Z]+", text.lower()))
    return bool(words & WEATHER_KEYWORDS)

def extract_location(text: str) -> str:
    clean_text = re.sub(r"[?!.,;]", "", text).strip()

    match = re.search(r"\b(?:in|for|at|around)\s+([a-zA-Z\s\-]+)$", clean_text, re.IGNORECASE)
    if match:
        candidate = match.group(1).strip()
        candidate = re.sub(r"\b(?:today|now|currently|right now|tomorrow)\b", "", candidate, flags=re.IGNORECASE).strip()
        if candidate:
            return candidate

    stopwords = {"Can", "Could", "Would", "Tell", "What", "How", "Is", "The", "Current", "Weather", "Temperature", "Sky", "Please"}
    words = clean_text.split()
    capitalized = [w for w in words if w[0].isupper() and w not in stopwords]
    if capitalized:
        return " ".join(capitalized)

    return ""

def get_coordinates(location: str):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": location, "count": 1, "language": "en", "format": "json"}
    response = requests.get(geo_url, params=params, timeout=10)
    response.raise_for_status()
    results = response.json().get("results")
    return results[0] if results else None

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
    return response.json().get("current")

def describe_clouds(cloud_cover: int) -> str:
    if cloud_cover <= 10:
        return "there are no clouds in the sky"
    elif cloud_cover <= 50:
        return "there are a few clouds in the sky"
    else:
        return "there are a lot of clouds in the sky"

def main():
    while True:
        try:
            question = input("Ask?: ").strip()

            if not question:
                print("Error: Please enter a valid question.")
                continue

            if question.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            if not is_weather_question(question):
                print("Error: Sorry, I can only answer weather-related questions.")
                continue

            location = extract_location(question)
            if not location:
                print("Error: Could not identify a location in your question. Try asking like: 'What is the weather in Paris?'")
                continue

            place = get_coordinates(location)
            if not place:
                print(f"Error: Sorry, I could not find any location named '{location}'.")
                continue

            current = get_weather(place["latitude"], place["longitude"])
            if not current:
                print(f"Error: Weather data is currently unavailable for {place['name']}.")
                continue

            temp = round(current.get("temperature_2m", 0))
            humidity = round(current.get("relative_humidity_2m", 0))
            cloud = round(current.get("cloud_cover", 0))
            wind = round(current.get("wind_speed_10m", 0))
            sky_desc = describe_clouds(cloud)

            print(
                f"The current weather in {place['name']} is a temperature of {temp} degrees (C), "
                f"a humidity of {humidity}%, {sky_desc} and a wind of {wind}km/h."
            )

        except requests.exceptions.RequestException:
            print("Error: Failed to connect to the weather service. Please check your internet connection.")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting chat-bot.")
            break
        except Exception as e:
            print(f"Error: Something went wrong ({e}).")

if __name__ == "__main__":
    main()
