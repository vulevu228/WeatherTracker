# 🌦️ Weather Tracker – 20 Cities, Hourly + 10-Year Daily History

![Hourly logger](https://github.com/vulevu228/WeatherTracker/actions/workflows/weather_logger.yml/badge.svg)
![Daily history](https://github.com/vulevu228/WeatherTracker/actions/workflows/history_daily.yml/badge.svg)

Automated weather data pipelines for **20 cities**: Germany, the core Northern European power markets
(Nordics, Netherlands, UK), the main EU capitals from sea climate to continental to Mediterranean, and
four cities outside Europe, two of them in the southern hemisphere (seasons reversed).
Started in May 2026 with London and Hamburg (one of my first data projects); extended to 20 cities on 9 Dec 2026.

> **Status: ongoing.** Two GitHub Actions keep adding data: every hour (live readings) and every
> day (history). The files below grow on their own.

---

## 📦 Datasets

| File | What one row is | Source | Rows (9 Dec 2026) | Period | Updated |
| :--- | :--- | :--- | ---: | :--- | :--- |
| `overnight_weather.csv` | one live reading, one city | OpenWeather current-weather API | 5,502 | 10 May 2026 → now (18 of the 20 cities from 9 Dec 2026) | every hour |
| `data/hourly_backfill.csv` | one hour, one city | Open-Meteo (ERA5 archive + forecast API past hours) | 92,196 | 10 May 2026 → 9 Dec 2026 09:00 UTC, the 18 cities added on 9 Dec | once (fixed) |
| `data/history_daily.csv` | one day, one city | Open-Meteo Historical Weather API (ERA5) | 79,800 | 1 Jan 2016 → ~6 days ago | every day |

**Live and model data are never mixed in one file.** OpenWeather gives a live reading; ERA5 is a model
reanalysis on a ~9-25 km grid. The backfill only fills the time *before* a city's first live reading,
so the 18 new cities have the same hourly history as London and Hamburg. In Power BI every hourly row
carries a `source` column (`OpenWeather live` / `Open-Meteo backfill`).

**Is the backfill close to the live data?** Checked on London and Hamburg, which have both
(10 May – 30 Nov 2026, same hours):

| City | Matching hours | Correlation | Median gap per hour | Mean gap (live − model) |
| :--- | ---: | ---: | ---: | ---: |
| Hamburg | 2,595 | 0.972 | 0.93 °C | −0.60 °C |
| London | 2,816 | 0.984 | 0.77 °C | −0.10 °C |

### Columns

`overnight_weather.csv` and `data/hourly_backfill.csv` (same 7 columns):

| Column | Meaning | Unit |
| :--- | :--- | :--- |
| `timestamp` | time of the reading, **UTC**, format `dd/mm/yyyy HH:MM` | – |
| `city` | city name, see `cities.py` | – |
| `temp_c` | air temperature | °C |
| `humidity_pct` | relative humidity | % |
| `pressure_hpa` | air pressure (sea level for the backfill) | hPa |
| `wind_speed` | wind speed (10 m for the backfill) | m/s |
| `description` | weather condition in words; backfill WMO codes are mapped to the same words (`backfill_hourly.py`) | – |

`data/history_daily.csv` (one row per city per day, ISO date `yyyy-mm-dd`, local day of the city):

| Column | Meaning | Unit |
| :--- | :--- | :--- |
| `date`, `city`, `country`, `lat`, `lon` | day and place (country = ISO code) | –, ° |
| `temp_mean_c`, `temp_max_c`, `temp_min_c` | daily mean / max / min temperature at 2 m | °C |
| `precip_mm` | precipitation total | mm per day |
| `humidity_mean_pct` | mean relative humidity | % |
| `pressure_msl_hpa` | mean sea-level pressure | hPa |
| `wind_mean_ms`, `wind_max_ms` | mean / max wind speed at 10 m | m/s |
| `sunshine_h` | sunshine duration | hours per day |
| `weather_code` | most severe WMO weather code of the day | code |

### Load it

```python
import pandas as pd
base = "https://raw.githubusercontent.com/vulevu228/WeatherTracker/main/"
live = pd.read_csv(base + "overnight_weather.csv")
live["timestamp"] = pd.to_datetime(live["timestamp"], format="%d/%m/%Y %H:%M", utc=True)
daily = pd.read_csv(base + "data/history_daily.csv", parse_dates=["date"])
```

---

## 🌍 Seasonality, 2016–2025

![Monthly temperature cycle per city](images/seasonality.png)

Line = mean daily temperature per calendar month (10 years), band = mean daily min to mean daily max.
"Swing" = warmest month minus coldest month in °C. Sea air keeps it small: Amsterdam 13.8 °C, London 14.0 °C,
Hamburg 16.1 °C. Inland and continental cities swing more: Helsinki and Vienna 21.1 °C, Madrid 22.1 °C,
New York 24.7 °C (largest). Sydney (10.6 °C) and Cape Town (8.2 °C, smallest) are orange: southern
hemisphere, so their warmest month is January. Chart: `scripts/seasonality_chart.py`.

---

## 📈 Power BI dashboard (`weather-tracker.pbip`)

**Overview** – hourly temperature per city and how often each weather condition occurs; a city list
on the left (London + Hamburg selected by default, Ctrl+click to add cities).

![Overview page](images/weather-tracker.png)

**Seasonality** – pick one city: warmest and coldest month, seasonal swing, this year vs the 10-year
average (complete months only), monthly temperature and rain; the bar chart compares all 20 cities.

![Seasonality page](images/seasonality-page.png)

The report reads the CSV files from the local clone (`File.Contents`), so after cloning change the
folder path in Power Query (*Transform data → Source*) and press Refresh.

---

## 🚀 How it works

| Part | What it does |
| :--- | :--- |
| `cities.py` | the 20 cities with coordinates; used by every script so live and archive point at the same place |
| `weather_logger.py` + `weather_logger.yml` | every hour: one OpenWeather request per city, appended to `overnight_weather.csv` |
| `history_daily.py` + `history_daily.yml` | every day: per city, only the days after the last date in the file (first run filled 10 years) |
| `backfill_hourly.py` | one-off: hourly data for the 18 new cities before their first live reading |
| `scripts/seasonality_chart.py` | draws `images/seasonality.png` |

Both workflows share one concurrency group, so they never push at the same time; a failed push is
retried 5 times. Run locally: `pip install -r requirements.txt`, then `python history_daily.py`
(no key needed) or `python weather_logger.py` (needs `OPENWEATHER_API_KEY`).

**Known limits:** the hourly logger depends on GitHub's scheduler, so gaps between readings vary
(GitHub may start a scheduled run late or skip it). The live timestamp is the time of the run, not of
the station measurement. ERA5 arrives about 5 days late, so the daily history ends ~6 days before today.

---

## 🛠️ Tech stack

Python 3.12 (`requests`, `pandas`, `matplotlib`) · GitHub Actions · Power BI (PBIP, TMDL, DAX) ·
APIs: [OpenWeather](https://openweathermap.org/api) (live) and [Open-Meteo](https://open-meteo.com/)
Historical Weather API (ERA5, **CC BY 4.0**: weather data by Open-Meteo.com).

## 🛡️ Setup & security

The OpenWeather key lives only in GitHub Actions Secrets (`OPENWEATHER_API_KEY`) and a local `.env`
that is git-ignored. Open-Meteo needs no key.
