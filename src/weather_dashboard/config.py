"""Paths, API endpoints and analysis parameters in one place."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
FIGURES = ROOT / "reports" / "figures"
REPORTS = ROOT / "reports"

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

FORECAST_DAYS = 7
FORECAST_VARS = ["temperature_2m_max", "temperature_2m_min", "precipitation_sum",
                 "precipitation_probability_max", "wind_speed_10m_max", "weather_code"]
ARCHIVE_VARS = ["temperature_2m_max", "temperature_2m_min", "precipitation_sum"]

# Climate normal: WMO-style 30-year period, ±7-day window around each calendar day
NORMAL_START, NORMAL_END = 1995, 2024
WINDOW_DAYS = 7

DEFAULT_CITIES = ["Kyiv", "Lviv", "Odesa"]

for p in (DATA_RAW, FIGURES):
    p.mkdir(parents=True, exist_ok=True)
