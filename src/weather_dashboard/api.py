"""Thin Open-Meteo client: geocoding, 7-day forecast, ERA5 archive.

Responses are cached as JSON in data/raw so the pipeline is reproducible and
the 30-year archive (~11k rows per city) is downloaded only once.
"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import date

import pandas as pd
import requests

from . import config as C


@dataclass(frozen=True)
class Place:
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: str

    @property
    def label(self) -> str:
        return f"{self.name}, {self.country}"

    @property
    def slug(self) -> str:
        return self.name.lower().replace(" ", "-")


def _get(url: str, params: dict, cache: bool = True, max_age_h: float | None = None,
         retries: int = 3) -> dict:
    key = hashlib.sha1(json.dumps([url, params], sort_keys=True).encode()).hexdigest()[:16]
    path = C.DATA_RAW / f"{key}.json"
    if cache and path.exists():
        fresh = max_age_h is None or (time.time() - path.stat().st_mtime) < max_age_h * 3600
        if fresh:
            return json.loads(path.read_text(encoding="utf-8"))
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            data = r.json()
            if data.get("error"):
                raise RuntimeError(data.get("reason", "Open-Meteo error"))
            path.write_text(json.dumps(data), encoding="utf-8")
            return data
        except (requests.RequestException, RuntimeError):
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable")


def geocode(name: str) -> Place:
    data = _get(C.GEOCODE_URL, {"name": name, "count": 1, "language": "en", "format": "json"})
    return parse_place(data, name)


def parse_place(data: dict, query: str = "") -> Place:
    results = data.get("results") or []
    if not results:
        raise ValueError(f"City not found: {query!r}")
    r = results[0]
    return Place(r["name"], r.get("country", ""), float(r["latitude"]), float(r["longitude"]),
                 r.get("timezone", "auto"))


def forecast(place: Place) -> pd.DataFrame:
    data = _get(C.FORECAST_URL, {
        "latitude": place.latitude, "longitude": place.longitude,
        "daily": ",".join(C.FORECAST_VARS), "timezone": place.timezone,
        "forecast_days": C.FORECAST_DAYS,
    }, max_age_h=3)                                   # a forecast goes stale fast
    return parse_daily(data)


def archive(place: Place, start: int = C.NORMAL_START, end: int = C.NORMAL_END) -> pd.DataFrame:
    end_date = min(date(end, 12, 31), date.today())
    data = _get(C.ARCHIVE_URL, {
        "latitude": place.latitude, "longitude": place.longitude,
        "start_date": f"{start}-01-01", "end_date": end_date.isoformat(),
        "daily": ",".join(C.ARCHIVE_VARS), "timezone": place.timezone,
    })
    return parse_daily(data)


def parse_daily(data: dict) -> pd.DataFrame:
    """Open-Meteo `daily` block -> DataFrame indexed by date."""
    daily = data.get("daily")
    if not daily or "time" not in daily:
        raise ValueError("Response has no daily data")
    df = pd.DataFrame(daily)
    df["date"] = pd.to_datetime(df.pop("time"))
    return df.set_index("date").sort_index()
