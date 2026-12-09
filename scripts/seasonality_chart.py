"""Seasonality chart for the README: monthly temperature cycle per city, 2016-2025.

Line = mean of the daily mean temperature per calendar month; band = mean daily min .. mean daily max.
Reads data/history_daily.csv (run history_daily.py first), writes images/seasonality.png.
Run from the repo root: python scripts/seasonality_chart.py
"""

import matplotlib.pyplot as plt
import pandas as pd

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cities import CITIES  # noqa: E402

df = pd.read_csv("data/history_daily.csv", parse_dates=["date"])
df = df[df["date"].dt.year.between(2016, 2025)]  # 10 full years only
df["month"] = df["date"].dt.month
clim = df.groupby(["city", "month"])[["temp_mean_c", "temp_min_c", "temp_max_c"]].mean()

fig, axes = plt.subplots(4, 5, figsize=(16, 11), sharex=True, sharey=True)
for ax, (city, country, lat, _) in zip(axes.flat, CITIES):
    c = clim.loc[city]
    south = lat < 0
    color = "#d97706" if south else "#0369a1"
    ax.fill_between(c.index, c["temp_min_c"], c["temp_max_c"], color=color, alpha=0.18, lw=0)
    ax.plot(c.index, c["temp_mean_c"], color=color, lw=2)
    ax.axhline(0, color="#9ca3af", lw=0.6)
    swing = c["temp_mean_c"].max() - c["temp_mean_c"].min()
    ax.set_title(f"{city} ({country})", fontsize=11, loc="left")
    ax.text(0.98, 0.04, f"swing {swing:.1f} °C", transform=ax.transAxes, ha="right", fontsize=8.5, color="#374151")
    ax.set_xticks([1, 4, 7, 10], ["Jan", "Apr", "Jul", "Oct"])
    ax.grid(alpha=0.25)
for ax in axes[:, 0]:
    ax.set_ylabel("°C")
fig.suptitle(
    "Monthly temperature cycle, 2016–2025 (line = mean daily temperature, band = mean daily min to max; "
    "orange = southern hemisphere)\nSource: Open-Meteo Historical Weather API, ERA5 reanalysis (CC BY 4.0)",
    fontsize=11.5, x=0.01, ha="left",
)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig("images/seasonality.png", dpi=110)
print("saved images/seasonality.png; 'swing' = warmest minus coldest month, °C")
