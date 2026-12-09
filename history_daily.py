"""Daily weather history for the 20 cities in cities.py, from 2016-01-01 until ~6 days ago.

Source: Open-Meteo Historical Weather API (ERA5 / ERA5-Land reanalysis, CC BY 4.0, free, no key).
ERA5 is a gridded reanalysis (~9-25 km cells), not a station reading, so it is kept in its own
file and never mixed with the hourly OpenWeather live log (overnight_weather.csv).

Incremental: per city it only asks for the days after the last date already in the file.
First run = full backfill (~10 years x 20 cities); later runs (daily workflow) add a few days.
"""

import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

from cities import CITIES

OUT = Path("data/history_daily.csv")
START = date(2016, 1, 1)
LAG_DAYS = 6  # ERA5 is published with ~5 days delay; the last days are filled in later
API = "https://archive-api.open-meteo.com/v1/archive"

# Open-Meteo name -> our column name (unit in the name)
VARS = {
    "temperature_2m_mean": "temp_mean_c",
    "temperature_2m_max": "temp_max_c",
    "temperature_2m_min": "temp_min_c",
    "precipitation_sum": "precip_mm",
    "relative_humidity_2m_mean": "humidity_mean_pct",
    "pressure_msl_mean": "pressure_msl_hpa",
    "wind_speed_10m_mean": "wind_mean_ms",
    "wind_speed_10m_max": "wind_max_ms",
    "sunshine_duration": "sunshine_h",
    "weather_code": "weather_code",
}
COLS = ["date", "city", "country", "lat", "lon", *VARS.values()]


def log(msg):
    print(msg, flush=True)


def fetch(session, lat, lon, start, end):
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "daily": ",".join(VARS), "wind_speed_unit": "ms", "timezone": "auto",
    }
    for attempt in range(4):
        r = session.get(API, params=params, timeout=120)
        if r.status_code == 429:  # rate limit: wait and retry
            time.sleep(60 * (attempt + 1))
            continue
        r.raise_for_status()
        d = r.json()["daily"]
        df = pd.DataFrame(d).rename(columns={"time": "date", **VARS})
        df["sunshine_h"] = (df["sunshine_h"] / 3600).round(2)  # API gives seconds
        return df
    raise RuntimeError("still rate-limited after 4 tries")


def main():
    old = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=COLS)
    last = old.groupby("city")["date"].max().to_dict()
    end = date.today() - timedelta(days=LAG_DAYS)
    new_parts, failed = [], []

    with requests.Session() as s:
        for city, country, lat, lon in CITIES:
            start = date.fromisoformat(last[city]) + timedelta(days=1) if city in last else START
            if start > end:
                log(f"= {city}: up to date ({last[city]})")
                continue
            try:
                df = fetch(s, lat, lon, start, end)
            except Exception as e:  # one city failing must not lose the others
                log(f"! {city}: {e}")
                failed.append(city)
                continue
            df = df.dropna(subset=["temp_mean_c"])  # days ERA5 has not filled yet
            df.insert(1, "city", city)
            df.insert(2, "country", country)
            df.insert(3, "lat", lat)
            df.insert(4, "lon", lon)
            new_parts.append(df[COLS])
            log(f"+ {city}: {len(df):,} days ({start} .. {end})")
            time.sleep(3 if start == START else 0.5)  # be gentle on the free API

    if new_parts:
        all_rows = pd.concat([old, *new_parts], ignore_index=True)
        all_rows = all_rows.drop_duplicates(["date", "city"], keep="last").sort_values(["city", "date"])
        OUT.parent.mkdir(exist_ok=True)
        all_rows.to_csv(OUT, index=False)
        log(f"saved {len(all_rows):,} rows to {OUT}")
    else:
        log("nothing new")
    if failed:
        sys.exit(f"failed cities: {', '.join(failed)}")


if __name__ == "__main__":
    main()
