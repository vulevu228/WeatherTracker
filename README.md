# 🌦️ Hourly Weather Data Tracker

![Weather Log Automation](https://github.com/vulevu228/WeatherTracker/actions/workflows/weather_logger.yml/badge.svg)

*One of my first data projects (May 2026).*

Automated weather data pipelines for **20 cities**: Germany, Vattenfall-style core power markets (Nordics, Netherlands, UK), the main EU capitals and four non-European cities, two of them in the southern hemisphere. Two datasets, kept apart on purpose:

| Dataset | Source | Resolution | Since | Updated |
| :--- | :--- | :--- | :--- | :--- |
| `overnight_weather.csv` | OpenWeather current-weather API (live) | hourly | May 2026 (London + Hamburg), 20 cities from Dec 2026 | every hour |
| `data/history_daily.csv` | Open-Meteo Historical Weather API, ERA5 reanalysis | daily | 2016-01-01 | every day (ERA5 lags ~5 days) |

The live log is a snapshot reading; ERA5 is a model reanalysis on a ~9-25 km grid. They measure slightly different things, so they are never merged into one column.

> **Status: ongoing.** The GitHub Action keeps polling and appending hourly,
> so the dataset (and the numbers in the dashboard below) grow every day —
> this isn't a finished, fixed-size dataset like the rest of this account's
> Power BI projects.

---

## 🌍 Seasonality, 2016–2025

![Monthly temperature cycle per city](images/seasonality.png)

Line = mean daily temperature per calendar month (10 years), band = mean daily min to mean daily max.
"Swing" = warmest month minus coldest month in °C. Sea air keeps it small: Amsterdam 13.8 °C, London 14.0 °C,
Hamburg 16.1 °C. Inland and continental cities swing more: Helsinki and Vienna 21.1 °C, Madrid 22.1 °C,
New York 24.7 °C (largest). Sydney (10.6 °C) and Cape Town (8.2 °C, smallest) are orange: southern
hemisphere, so their warmest month is January. Chart: `scripts/seasonality_chart.py`.

---

## 📈 Dashboard

![Weather Tracker Dashboard](images/weather-tracker.png)

`weather-tracker.pbip` — a small, single-page report since the dataset is
still short (a few thousand rows so far): average temperature and humidity
for each city, a temperature-over-time line chart, and a weather-condition
frequency breakdown. Kept deliberately simple rather than over-building a
dashboard for data that's still accumulating. Light turquoise theme, easier
on the eyes than a plain white report background.

---

## 🚀 How it Works

* **Automation:** `weather_logger.yml` runs every hour; `history_daily.yml` runs once a day. Both share one concurrency group, so they never push at the same time. City list: `cities.py` (lat/lon, so the live API and the archive grid point at the same place).
* **History backfill:** `history_daily.py` is incremental: per city it only asks for days after the last date in the file. The first run filled 10 years for all 20 cities.
* **Data Collection:** A Python script fetches real-time metrics from the **OpenWeather API**.
* **Persistent Storage:** Data is automatically appended to `overnight_weather.csv` and committed back to the repository by the GitHub Action Bot.
* **Environment:** The pipeline runs on an `ubuntu-latest` runner using **Python 3.12**.

---

## 📊 Data Structure

The dataset is stored in `overnight_weather.csv` with the following columns:

| Column | Description |
| :--- | :--- |
| **timestamp** | Date and time of data retrieval (UTC) |
| **city** | The city being tracked (see `cities.py`) |
| **temp_c** | Current temperature in Celsius |
| **humidity_pct** | Humidity level as a percentage |
| **pressure** | Atmospheric pressure (hPa) |
| **wind_speed** | Wind speed in meters/second |
| **description** | Short weather condition summary (e.g., "broken clouds") |

`data/history_daily.csv` (one row per city per day): `date`, `city`, `country`, `lat`, `lon`, `temp_mean_c`, `temp_max_c`, `temp_min_c`, `precip_mm`, `humidity_mean_pct`, `pressure_msl_hpa`, `wind_mean_ms`, `wind_max_ms`, `sunshine_h` (hours of sunshine per day), `weather_code` (WMO code).

---

## 🛠️ Tech Stack

* **Language:** Python 3.12
* **Libraries:** `requests`, `pandas`
* **CI/CD:** GitHub Actions
* **APIs:** OpenWeatherMap API (live), [Open-Meteo](https://open-meteo.com/) Historical Weather API (ERA5, CC BY 4.0)

---

## 🛡️ Setup & Security

1.  **Secrets:** The API key is stored securely in GitHub Actions Secrets as `OPENWEATHER_API_KEY`.
2.  **Environment:** The project uses `PYTHONUNBUFFERED` logging to ensure live tracking of the execution within GitHub's runner logs.
3.  **Safe CSV Handling:** The `.gitignore` is configured to ignore local temporary files while allowing the central data CSV to be updated by the automation.
