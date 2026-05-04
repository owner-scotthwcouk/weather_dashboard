# Terminal Flow
# 1. Ask user for city name
# 2. If user types 'exit', stop program
# 3. Build API request URL
# 4. Send request
# 5. If error (bad city, network), show message
# 6. Extract needed fields from JSON
# 7. Print weather in a clean format
# 8. Loop back to step 1

import json
import requests
from dotenv import load_dotenv
import os

try:
    import streamlit as st
except ImportError:
    st = None

load_dotenv()


def get_api_key():
    """Read the API key from environment variables or Streamlit secrets."""
    api_key = os.getenv("APPID")
    if api_key:
        return api_key

    if st is not None:
        return st.secrets.get("APPID")

    return None

def build_api_url(city_name):
    """Constructs the API URL for the given city name."""
    base_url = "https://api.openweathermap.org/data/2.5/weather"
    api_key = get_api_key()
    return f"{base_url}?q={city_name}&appid={api_key}&units=metric"

def fetch_weather(url):
    """Sends a GET request to the specified URL and returns the response object."""
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx and 5xx)
        return response
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {e}")
        return None

def build_forecast_url(city_name):
    """Constructs the forecast API URL for the given city name."""
    base_url = "https://api.openweathermap.org/data/2.5/forecast"
    api_key = get_api_key()
    return f"{base_url}?q={city_name}&appid={api_key}&units=metric"

def fetch_forecast(url):
    """Fetches forecast data."""
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        print(f"Error fetching forecast data: {e}")
        return None

def main_loop():
    """Main loop that continues to ask for city names and display weather until the user types 'exit'."""
    while True:
        city = input("Enter a city name to get the current weather (or type 'exit' to quit): ").strip()
        if city.lower() == "exit":
            print("Exiting the program. Goodbye!")
            break
        
        url = build_api_url(city)
        response = fetch_weather(url)
        if response is None:
            continue
        
        if not check_response(response, city):
            continue
        
        # Extract needed fields from JSON
        data = response.json()
        weather_desc = data['weather'][0]['description']
        temp_c = data['main']['temp']
        feels_like = data['main']['feels_like']
        humidity = data['main']['humidity']
        wind_speed = data['wind']['speed']
        
        # Print weather in a clean format
        print(f"Current weather in {city}:")
        print(f"Temperature: {temp_c:.2f}°C")
        print(f"Feels like: {feels_like:.2f}°C")
        print(f"Weather: {weather_desc}")
        print(f"Humidity: {humidity}%")
        print(f"Wind speed: {wind_speed:.2f} m/s")
        print()

if __name__ == "__main__":
    main_loop()
