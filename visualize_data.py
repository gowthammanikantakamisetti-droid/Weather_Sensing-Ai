
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Locate database
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "weather.db"

# Load data
connection = sqlite3.connect(DB_PATH)

df = pd.read_sql_query(
    "SELECT * FROM weather ORDER BY date",
    connection
)

connection.close()

df["date"] = pd.to_datetime(df["date"])

print("DATA ANALYSIS")
print("Total records:", len(df))
print("\nDataset information:")
print(df.describe())

# 1. Daily temperature graph
plt.figure(figsize=(12, 5))

plt.plot(
    df["date"],
    df["temperature_max"],
    label="Maximum Temperature"
)

plt.plot(
    df["date"],
    df["temperature_min"],
    label="Minimum Temperature"
)

plt.title("Daily Temperature Trends")
plt.xlabel("Date")
plt.ylabel("Temperature (°C)")
plt.legend()
plt.grid()

plt.tight_layout()
plt.savefig("temperature_trends.png")
plt.show()


# 2. Monthly average temperature
df["month"] = df["date"].dt.month

monthly = df.groupby("month")[
    "temperature_max"
].mean()

plt.figure(figsize=(10, 5))

plt.bar(
    monthly.index,
    monthly.values
)

plt.title("Monthly Average Maximum Temperature")
plt.xlabel("Month")
plt.ylabel("Temperature (°C)")
plt.xticks(range(1, 13))
plt.grid(axis="y")

plt.tight_layout()
plt.savefig("monthly_temperature.png")
plt.show()


# 3. Rainfall analysis
plt.figure(figsize=(12, 5))

plt.plot(
    df["date"],
    df["rainfall"]
)

plt.title("Daily Rainfall Analysis")
plt.xlabel("Date")
plt.ylabel("Rainfall (mm)")
plt.grid()

plt.tight_layout()
plt.savefig("rainfall_analysis.png")
plt.show(block=False)

plt.show()
input("Press Enter to Finsh")


print("\nEDA COMPLETED SUCCESSFULLY!")
