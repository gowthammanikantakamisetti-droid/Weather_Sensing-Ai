
import sqlite3
import pandas as pd

connection = sqlite3.connect("data/weather.db")

print("\n1. TOTAL WEATHER RECORDS")

query1 = """
SELECT COUNT(*)
FROM weather;
"""

print(pd.read_sql_query(query1, connection))


print("\n2. AVERAGE MAXIMUM TEMPERATURE")

query2 = """
SELECT ROUND(AVG(temperature_max), 2)
FROM weather;
"""

print(pd.read_sql_query(query2, connection))


print("\n3. HOTTEST 10 DAYS")

query3 = """
SELECT date, temperature_max
FROM weather
ORDER BY temperature_max DESC
LIMIT 10;
"""

print(pd.read_sql_query(query3, connection))


print("\n4. TOTAL RAINFALL")

query4 = """
SELECT ROUND(SUM(rainfall), 2)
FROM weather;
"""

print(pd.read_sql_query(query4, connection))


print("\n5. MONTHLY TEMPERATURE ANALYSIS")

query5 = """
SELECT
    strftime('%Y-%m', date) AS month,
    ROUND(AVG(temperature_max), 2) AS avg_temperature
FROM weather
GROUP BY month
ORDER BY month;
"""

print(pd.read_sql_query(query5, connection))

connection.close()
