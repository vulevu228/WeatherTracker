"""One-off hourly backfill for the 18 cities added on 2026-12-09, so every city has hourly data
from the start of the live log (2026-05-10) like London and Hamburg.

Writes data/hourly_backfill.csv in the SAME 7 columns as overnight_weather.csv, but it is a
different source: Open-Meteo hourly model data (ERA5 archive, plus the Open-Meteo forecast API's
past hours for the last ~6 days ERA5 has not published yet). Power BI labels each row by file
(column "source"), so backfilled hours are never mistaken for live OpenWeather readings.

Window per city: 2026-05-10 00:00 UTC up to (not including) that city's first live row.
WMO weather codes are mapped to OpenWeather-style words so the condition chart uses one vocabulary.
"""

import csv
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests

from cities import CITIES

LIVE = Path("overnight_weather.csv")
OUT = Path("data/hourly_backfill.csv")
START = datetime(2026, 5, 10)
SKIP = {"London", "Hamburg"}  # have live data since May
VARS = "temperature_2m,relative_humidity_2m,pressure_msl,wind_speed_10m,weather_code"

WMO = {
    0: "clear sky", 1: "few clouds", 2: "scattered clouds", 3: "overcast clouds",
    45: "fog", 48: "fog",
    51: "light intensity drizzle", 53: "drizzle", 55: "heavy intensity drizzle",
    56: "freezing drizzle", 57: "freezing drizzle",
    61: "light rain", 63: "moderate rain", 65: "heavy intensity rain",
    66: "freezing rain", 67: "freezing rain",
    71: "light snow", 73: "snow", 75: "heavy snow", 77: "snow",
    80: "light intensity shower rain", 81: "shower rain", 82: "heavy intensity shower rain",
    85: "light shower snow", 86: "heavy shower snow",
    95: "thunderstorm", 96: "thunderstorm with hail", 99: "thunderstorm with hail",
}


def first_live(city):
    with LIVE.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["city"] == city:
                return datetime.strptime(row["timestamp"], "%d/%m/%Y %H:%M")
    raise SystemExit(f"{city} has no live row yet")


def get(session, url, lat, lon, d0, d1):
    params = {"latitude": lat, "longitude": lon, "start_date": d0.isoformat(), "end_date": d1.isoformat(),
              "hourly": VARS, "wind_speed_unit": "ms", "timezone": "UTC"}
    for attempt in range(4):
        r = session.get(url, params=params, timeout=120)
        if r.status_code == 429:
            time.sleep(60 * (attempt + 1))
            continue
        r.raise_for_status()
        h = r.json()["hourly"]
        return {t: (h["temperature_2m"][i], h["relative_humidity_2m"][i], h["pressure_msl"][i],
                    h["wind_speed_10m"][i], h["weather_code"][i]) for i, t in enumerate(h["time"])}
    raise RuntimeError("rate-limited")


rows = []
with requests.Session() as s:
    for city, country, lat, lon in CITIES:
        if city in SKIP:
            continue
        end = first_live(city)
        archive = get(s, "https://archive-api.open-meteo.com/v1/archive", lat, lon, START.date(), end.date())
        recent = get(s, "https://api.open-meteo.com/v1/forecast", lat, lon, end.date() - timedelta(days=10), end.date())
        n = 0
        t = START
        while t < end:
            key = t.strftime("%Y-%m-%dT%H:%M")
            v = archive.get(key)
            if v is None or v[0] is None:  # ERA5 not published yet -> forecast API's past hours
                v = recent.get(key)
            if v is not None and v[0] is not None:
                temp, hum, pres, wind, code = v
                rows.append([t.strftime("%d/%m/%Y %H:%M"), city, f"{temp:.2f}", str(round(hum)), str(round(pres)),
                             f"{wind:.2f}", WMO.get(int(code), "unknown")])
                n += 1
            t += timedelta(hours=1)
        print(f"+ {city}: {n:,} hours ({START:%Y-%m-%d} .. {end:%Y-%m-%d %H:%M} UTC, exclusive)", flush=True)
        time.sleep(1)

OUT.parent.mkdir(exist_ok=True)
with OUT.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["timestamp", "city", "temp_c", "humidity_pct", "pressure_hpa", "wind_speed", "description"])
    w.writerows(rows)
print(f"saved {len(rows):,} rows to {OUT}")
