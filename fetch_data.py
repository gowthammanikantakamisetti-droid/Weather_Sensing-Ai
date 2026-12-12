
import requests
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import date, timedelta

# Project location
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "weather.db"

# Tadepalligudem coordinates
LATITUDE = 16.815
LONGITUDE = 81.526

CITY = "Tadepalligudem"


# Step 1: Connect to weather API
def get_weather_data():

    url = "https://archive-api.open-meteo.com/v1/archive"

    end_date = date.today() - timedelta(days=5)
    start_date = date(2020, 1, 1)

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "wind_speed_10m_max"
        ],
        "timezone": "Asia/Kolkata"
    }

    print("Connecting to Open-Meteo API...")

    response = requests.get(
        url,
        params=params,
        timeout=60
    )

    response.raise_for_status()

    return response.json()


# Step 2: Convert JSON into a DataFrame
def process_data(weather):

    daily = weather["daily"]

    df = pd.DataFrame({
        "date": daily["time"],
        "temperature_max": daily["temperature_2m_max"],
        "temperature_min": daily["temperature_2m_min"],
        "rainfall": daily["precipitation_sum"],
        "wind_speed": daily["wind_speed_10m_max"]
    })

    df["city"] = CITY

    df["date"] = pd.to_datetime(df["date"])

    df = df.dropna()

    return df



# Step 3: Save data into SQL database
def save_data(df):

    with sqlite3.connect(DB_PATH) as connection:

        # Append new records without deleting existing data
        df.to_sql(
            "weather",
            connection,
            if_exists="append",
            index=False
        )

        # Remove duplicate dates, keeping the newest record
        connection.execute("""
            DELETE FROM weather
            WHERE rowid NOT IN (
                SELECT MAX(rowid)
                FROM weather
                GROUP BY date
            )
        """)

        connection.commit()

    print("Weather data updated successfully!")


# Step 4: Main program
if __name__ == "__main__":

    try:
        print("Starting WeatherSense AI data update...")

        weather = get_weather_data()
        df = process_data(weather)

        print("Records received:", len(df))

        save_data(df)

        print("\nDATA COLLECTION SUCCESSFUL!")
        print("Total records fetched:", len(df))
        print("Latest date:", df["date"].max())

    except requests.RequestException as error:
        print("API connection error:", error)

    except (KeyError, ValueError) as error:
        print("Data processing error:", error)

    except Exception as error:
        print("Unexpected error:", error)
