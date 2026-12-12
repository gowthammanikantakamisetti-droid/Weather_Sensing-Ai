
import time
import sqlite3
from pathlib import Path
from datetime import timedelta

import joblib
import numpy as np
import pandas as pd
import requests
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "weather.db"
MODEL_PATH = BASE_DIR / "models" / "weather_model.joblib"

# PAGE SETTINGS
st.set_page_config(
    page_title="WeatherSense AI",
    page_icon="🌦️",
    layout="wide"
)

# CUSTOM DESIGN
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071426, #102744);
    color: #f1f5f9;
}

.block-container {
    padding-top: 2rem;
    max-width: 1400px;
}

h1 {
    color: #60a5fa !important;
    font-size: 42px !important;
}

h2, h3 {
    color: #e2e8f0 !important;
}

[data-testid="stMetric"] {
    background: #142c49;
    border: 1px solid #315579;
    padding: 22px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #93c5fd !important;
}

[data-testid="stMetricValue"] {
    color: white !important;
}

hr {
    border-color: #315579;
}
</style>
""", unsafe_allow_html=True)


st.title("🌦️ WeatherSense AI")
st.caption("Real-time weather and machine learning dashboard")
st.write("Location: Tadepalligudem, Andhra Pradesh")

# LIVE WEATHER SECTION

st.divider()
st.header("🌤️ Live Weather")

LATITUDE = 16.815
LONGITUDE = 81.526

@st.cache_data(ttl=600)
def get_live_forecast():

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "wind_speed_10m"
        ],
          "daily": [
    "temperature_2m_max",
    "temperature_2m_min",
    "precipitation_sum",
    "weather_code",
    "wind_speed_10m_max"
        ],
        "forecast_days": 7,
        "timezone": "Asia/Kolkata"
    }

   
    for attempt in range(3):
        try:
            response = requests.get(
                url,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            return response.json()

        except requests.RequestException:
            if attempt == 2:
                raise


try:
    live_data = get_live_forecast()

    current = live_data["current"]
    daily = live_data["daily"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Current Temperature",
        f"{current['temperature_2m']} °C"
    )

    col2.metric(
        "Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    col3.metric(
        "Humidity",
        f"{current['relative_humidity_2m']} %"
    )

    col4.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    st.caption(f"Weather updated: {current['time']}")

    st.subheader("📅 7-Day Weather Forecast")

    def weather_description(code):
        if code == 0:
            return "Clear Sky"
        elif code in [1, 2]:
            return "Mainly Clear / Partly Cloudy"
        elif code == 3:
            return "Overcast"
        elif code in [45, 48]:
            return "Fog"
        elif code in [51, 53, 55, 56, 57]:
            return "Drizzle"
        elif code in [61, 63, 65, 66, 67]:
            return "Rain"
        elif code in [71, 73, 75, 77]:
            return "Snow"
        elif code in [80, 81, 82]:
            return "Rain Showers"
        elif code in [85, 86]:
            return "Snow Showers"
        elif code in [95, 96, 99]:
            return "Thunderstorm"
        else:
            return "Unknown"

    forecast_df = pd.DataFrame({
        "Date": daily["time"],
        "Weather": [
            weather_description(code)
            for code in daily["weather_code"]
        ],
        "Maximum Temperature (°C)": daily["temperature_2m_max"],
        "Minimum Temperature (°C)": daily["temperature_2m_min"],
        "Rainfall (mm)": daily["precipitation_sum"]
    })

    st.dataframe(forecast_df, use_container_width=True)
    csv_data = forecast_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download 7-Day Forecast CSV",
        data=csv_data,
        file_name="WeatherSense_AI_Forecast.csv",
        mime="text/csv"
    )

    st.subheader("🌡️ Forecast Temperature Trends")

    chart_df = forecast_df.set_index("Date")[
        ["Maximum Temperature (°C)", "Minimum Temperature (°C)"]
    ]

    st.line_chart(chart_df)


    # SMART WEATHER ALERTS
    st.divider()
    st.header("🚨 Smart Weather Alerts")

    alerts = []

    for index, row in forecast_df.iterrows():
        date = row["Date"]
        weather = row["Weather"]
        max_temp = row["Maximum Temperature (°C)"]
        rainfall = row["Rainfall (mm)"]
        wind = daily["wind_speed_10m_max"][index] if "wind_speed_10m_max" in daily else None

        if rainfall >= 20:
            alerts.append(f"🌧️ {date}: Heavy rainfall expected ({rainfall} mm).")

        if max_temp >= 38:
            alerts.append(f"🌡️ {date}: High temperature expected ({max_temp} °C).")

        if wind is not None and wind >= 40:
            alerts.append(f"💨 {date}: Strong winds expected ({wind} km/h).")

        if weather == "Thunderstorm":
            alerts.append(f"⛈️ {date}: Thunderstorm expected.")

    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.success("No major weather alerts for the next 7 days.")

except requests.RequestException as error:
    st.error(f"Live weather connection failed: {error}")

except (KeyError, ValueError) as error:
    st.error(f"Weather data processing error: {error}")

# Load historical weather data
@st.cache_data(ttl=300)
def load_data():
    connection = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT * FROM weather ORDER BY date",
        connection
    )
    connection.close()

    df["date"] = pd.to_datetime(df["date"])
    return df

# Fetch live weather
@st.cache_data(ttl=300)
def get_live_weather():
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": 16.815,
        "longitude": 81.526,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "wind_speed_10m"
        ],
        "timezone": "Asia/Kolkata"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()["current"]

try:
    df = load_data()

    if df.empty:
        st.error("No historical weather data found.")
        st.stop()

except Exception as error:
    st.error(f"Could not load database: {error}")
    st.stop()

# Live weather section
st.header("📍 Current Weather")


if st.button("🔄 Refresh Weather Data"):
    get_live_forecast.clear()
    get_live_weather.clear()
    st.cache_data.clear()
    st.rerun()

try:
    current = get_live_weather()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Temperature",
        f"{current['temperature_2m']} °C"
    )

    col2.metric(
        "Humidity",
        f"{current['relative_humidity_2m']} %"
    )

    col3.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

except Exception:
    st.warning("Live weather is temporarily unavailable.")


# Historical weather overview
st.header("📊 Historical Weather Analysis")

# Date filters
st.subheader("📅 Select Date Range")

min_date = df["date"].min().date()
max_date = df["date"].max().date()

col_start, col_end = st.columns(2)

with col_start:
    start_date = st.date_input(
        "Start Date",
        value=max(min_date, max_date - timedelta(days=365)),
        min_value=min_date,
        max_value=max_date
    )

with col_end:
    end_date = st.date_input(
        "End Date",
        value=max_date,
        min_value=min_date,
        max_value=max_date
    )

if start_date > end_date:
    st.error("Start date must be before end date.")
    st.stop()

filtered_df = df[
    (df["date"].dt.date >= start_date) &
    (df["date"].dt.date <= end_date)
].copy()

# Metrics for selected period
col1, col2, col3 = st.columns(3)

col1.metric("Selected Records", len(filtered_df))

col2.metric(
    "Average Daily High",
    f"{filtered_df['temperature_max'].mean():.1f} °C"
)

col3.metric(
    "Total Rainfall",
    f"{filtered_df['rainfall'].sum():.1f} mm"
)

# Temperature chart
st.subheader("🌡️ Daily Temperature")

temperature_chart = filtered_df.set_index("date")[
    ["temperature_max", "temperature_min"]
]

st.line_chart(temperature_chart)

# Rainfall chart
st.subheader("🌧️ Rainfall History")

monthly_rainfall = (
    filtered_df.set_index("date")["rainfall"]
    .resample("ME")
    .sum()
)

st.bar_chart(monthly_rainfall)

# Wind chart
st.subheader("💨 Wind Speed History")

st.line_chart(
    filtered_df.set_index("date")["wind_speed"]
)


# AI TEMPERATURE PREDICTION
st.header("🤖 WeatherSense AI Prediction")

if MODEL_PATH.exists():

    try:
        saved = joblib.load(MODEL_PATH)

        # Load the model and feature names
        model = saved["model"]
        features = saved["features"]

        # Get latest weather record
        latest = df.sort_values("date").iloc[-1]

        prediction_date = (
            pd.to_datetime(latest["date"]) + pd.Timedelta(days=1)
        )

        day_number = prediction_date.dayofyear

        # Prepare input using the same features as training
        prediction_values = {
            "temperature_max": latest["temperature_max"],
            "temperature_min": latest["temperature_min"],
            "rainfall": latest["rainfall"],
            "wind_speed": latest["wind_speed"],
            "day_sin": np.sin(2 * np.pi * day_number / 365.25),
            "day_cos": np.cos(2 * np.pi * day_number / 365.25)
        }

        prediction_input = pd.DataFrame(
            [prediction_values]
        )[features]

        prediction = model.predict(prediction_input)[0]

        with st.container(border=True):

            st.subheader("🌡️ Next-Day Temperature Estimate")

            col1, col2 = st.columns(2)

            col1.metric(
                "Predicted Maximum Temperature",
                f"{prediction:.1f} °C"
            )

            col2.metric(
                "Prediction Date",
                prediction_date.strftime("%d %b %Y")
            )

            st.info(
                "This is a machine-learning estimate based on "
                "historical weather data, not an official forecast."
            )

            st.caption(
                f"Model MAE: {saved['mae']:.2f} °C | "
                f"RMSE: {saved['rmse']:.2f} °C | "
                f"R²: {saved['r2']:.3f}"
            )

            if prediction_date.date() < pd.Timestamp.today().date():
                st.warning(
                    "Your latest weather data is outdated. "
                    "Update your dataset before using this prediction."
                )

    except Exception as e:
        st.error(f"Prediction error: {e}")

else:
    st.warning("WeatherSense AI model not found. Train the model first.")




