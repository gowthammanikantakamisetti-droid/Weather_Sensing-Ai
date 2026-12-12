
import requests
import pandas as pd

# Tadepalligudem coordinates
LATITUDE = 16.815
LONGITUDE = 81.526

API_URL = "https://api.open-meteo.com/v1/forecast"


def get_live_weather():

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "weather_code",
            "wind_speed_10m"
        ],
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max",
            "weather_code"
        ],
        "forecast_days": 7,
        "timezone": "Asia/Kolkata"
    }

    print("Connecting to live weather API...")

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def process_live_weather(data):

    current = data["current"]
    daily = data["daily"]

    current_weather = {
        "temperature": current["temperature_2m"],
        "humidity": current["relative_humidity_2m"],
        "feels_like": current["apparent_temperature"],
        "precipitation": current["precipitation"],
        "wind_speed": current["wind_speed_10m"],
        "weather_code": current["weather_code"],
        "time": current["time"]
    }

    forecast = pd.DataFrame({
        "date": daily["time"],
        "temperature_max": daily["temperature_2m_max"],
        "temperature_min": daily["temperature_2m_min"],
        "rainfall": daily["precipitation_sum"],
        "wind_speed": daily["wind_speed_10m_max"],
        "weather_code": daily["weather_code"]
    })

    return current_weather, forecast


if __name__ == "__main__":

    try:
        data = get_live_weather()

        current, forecast = process_live_weather(data)

        print("\nLIVE WEATHER - TADEPALLIGUDEM")
        print("------------------------------")
        print("Temperature:", current["temperature"], "°C")
        print("Feels like:", current["feels_like"], "°C")
        print("Humidity:", current["humidity"], "%")
        print("Wind speed:", current["wind_speed"], "km/h")
        print("Last updated:", current["time"])

        print("\n7-DAY WEATHER FORECAST")
        print("------------------------------")
        print(forecast.to_string(index=False))

    except requests.RequestException as error:
        print("API connection error:", error)

    except (KeyError, ValueError) as error:
        print("Weather data processing error:", error)
