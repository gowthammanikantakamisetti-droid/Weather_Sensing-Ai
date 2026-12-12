# 🌦️ WeatherSense AI

### Real-Time Weather Analytics and Machine Learning Dashboard

WeatherSense AI is a beginner-friendly data science project that collects historical and live weather information, analyzes weather patterns, and predicts the next day's maximum temperature using machine learning.

## 🚀 Features

- Live weather information using Open-Meteo API
- Historical weather data collection
- SQLite database storage
- Data analysis using Python and SQL
- Temperature, rainfall and wind visualizations
- Interactive date-range filters
- Machine learning temperature prediction
- Interactive Streamlit dashboard

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming |
| Pandas | Data analysis |
| NumPy | Numerical calculations |
| SQLite | Database |
| SQL | Data queries |
| Scikit-learn | Machine learning |
| Random Forest | Temperature prediction |
| Matplotlib | Data visualization |
| Streamlit | Dashboard |
| Open-Meteo API | Weather data |

## 📁 Project Structure

```text
weather sensing ai/
│
├── data/
│   └── weather.db
│
├── models/
│   └── weather_model.joblib
│
├── src/
│
├── fetch_data.py
├── analyze_data.py
├── visualize_data.py
├── train_model.py
├── app.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Move into the project folder:

```bash
cd "weather sensing ai"
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## ▶️ Run the Project

Fetch weather data:

```bash
python fetch_data.py
```

Run the dashboard:

```bash
streamlit run app.py
```

## 🤖 Machine Learning

The project uses a Random Forest Regressor to estimate the next historical day's maximum temperature based on previous weather observations and seasonal features.

## 📊 Dashboard

The dashboard provides live weather information, historical weather analysis, interactive charts and an AI-powered temperature estimate.

## 🎯 Learning Objectives

- Working with real-world API data
- Data cleaning and preprocessing
- SQL database operations
- Exploratory data analysis
- Machine learning model development
- Data visualization
- Dashboard development

## 📌 Data Source

[Open-Meteo Weather API](https://open-meteo.com/)

## 👨‍💻 Author

**Gowtham Manikanta**

Data Science Portfolio Project