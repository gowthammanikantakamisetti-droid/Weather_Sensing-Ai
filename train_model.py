
import sqlite3
import numpy as np
import pandas as pd
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# Project paths
BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "data" / "weather.db"
MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)

MODEL_PATH = MODEL_DIR / "weather_model.joblib"


# STEP 1: Load weather data
def load_data():

    connection = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        "SELECT * FROM weather ORDER BY date",
        connection
    )

    connection.close()

    df["date"] = pd.to_datetime(df["date"])

    return df


# STEP 2: Prepare training data
def prepare_data(df):

    df = df.sort_values("date").copy()

    # Predict the following day's maximum temperature
    df["target"] = df["temperature_max"].shift(-1)

    next_date = df["date"].shift(-1)

    day = next_date.dt.dayofyear

    # Seasonal features
    df["day_sin"] = np.sin(
        2 * np.pi * day / 365.25
    )

    df["day_cos"] = np.cos(
        2 * np.pi * day / 365.25
    )

    features = [
        "temperature_max",
        "temperature_min",
        "rainfall",
        "wind_speed",
        "day_sin",
        "day_cos"
    ]

    dataset = df[features + ["target"]].dropna()

    X = dataset[features]
    y = dataset["target"]

    return X, y, features


# STEP 3: Train the model
def train_model():

    df = load_data()

    X, y, features = prepare_data(df)

    split = int(len(X) * 0.8)

    # Keep chronological order
    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    print("Training Machine Learning model...")

    model.fit(X_train, y_train)

    # Test predictions
    predictions = model.predict(X_test)

    # Evaluate performance
    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(y_test, predictions)

    # Simple baseline:
    # Predict tomorrow using today's maximum temperature
    baseline_predictions = X_test["temperature_max"]

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions
    )

    # Train final model using all labeled records
    model.fit(X, y)

    # Prepare the next-day prediction
    latest = df.iloc[-1]

    prediction_date = (
        latest["date"] + pd.Timedelta(days=1)
    )

    day = prediction_date.dayofyear

    prediction_input = pd.DataFrame([{
        "temperature_max": latest["temperature_max"],
        "temperature_min": latest["temperature_min"],
        "rainfall": latest["rainfall"],
        "wind_speed": latest["wind_speed"],
        "day_sin": np.sin(2 * np.pi * day / 365.25),
        "day_cos": np.cos(2 * np.pi * day / 365.25)
    }])[features]

    predicted_temperature = model.predict(
        prediction_input
    )[0]

    # Save trained model
    joblib.dump({
        "model": model,
        "features": features,
        "prediction_date": str(prediction_date.date()),
        "predicted_temp": float(predicted_temperature),
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
        "baseline_mae": float(baseline_mae)
    }, MODEL_PATH)

    # Display results
    print("\n------------------------------")
    print("MODEL TRAINING COMPLETED")
    print("------------------------------")

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    print("\nMODEL PERFORMANCE")

    print("MAE:", round(mae, 2), "°C")
    print("RMSE:", round(rmse, 2), "°C")
    print("R2 Score:", round(r2, 3))

    print(
        "Baseline MAE:",
        round(baseline_mae, 2),
        "°C"
    )

    print("\nNEXT DAY PREDICTION")

    print("Date:", prediction_date.date())

    print(
        "Predicted maximum temperature:",
        round(predicted_temperature, 2),
        "°C"
    )

    print("\nModel saved successfully!")


if __name__ == "__main__":
    train_model()
