"""Compare a forecast with the climate normal for the same calendar days."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C

WEATHER_CODES = {
    0: "clear", 1: "mostly clear", 2: "partly cloudy", 3: "overcast", 45: "fog", 48: "rime fog",
    51: "light drizzle", 53: "drizzle", 55: "dense drizzle", 56: "freezing drizzle",
    57: "freezing drizzle", 61: "light rain", 63: "rain", 65: "heavy rain",
    66: "freezing rain", 67: "freezing rain", 71: "light snow", 73: "snow", 75: "heavy snow",
    77: "snow grains", 80: "showers", 81: "showers", 82: "violent showers",
    85: "snow showers", 86: "snow showers", 95: "thunderstorm", 96: "thunderstorm, hail",
    99: "thunderstorm, hail",
}


def _doy_distance(a: np.ndarray, b: int) -> np.ndarray:
    """Circular day-of-year distance (handles the Dec→Jan wrap). The period is
    365.25 so leap and non-leap years wrap equally: Dec 31 ↔ Jan 1 ≈ 1 day."""
    d = np.abs(a - b).astype(float)
    return np.minimum(d, 365.25 - d)


def climate_normal(history: pd.DataFrame, dates: pd.DatetimeIndex,
                   window: int = C.WINDOW_DAYS) -> pd.DataFrame:
    """For each target date: mean / p10 / p90 of daily max & min temperature and
    mean precipitation over all history days within ±window calendar days."""
    hist_doy = history.index.dayofyear.to_numpy()
    rows = []
    for d in dates:
        sel = history[_doy_distance(hist_doy, d.dayofyear) <= window]
        tmax, tmin = sel["temperature_2m_max"].dropna(), sel["temperature_2m_min"].dropna()
        rows.append({
            "date": d,
            "normal_max": tmax.mean(), "normal_max_p10": tmax.quantile(.1),
            "normal_max_p90": tmax.quantile(.9),
            "normal_min": tmin.mean(), "normal_min_p10": tmin.quantile(.1),
            "normal_min_p90": tmin.quantile(.9),
            "normal_precip": sel["precipitation_sum"].mean(),
            "n_days": len(tmax),
        })
    return pd.DataFrame(rows).set_index("date")


def percentile_rank(history: pd.DataFrame, d: pd.Timestamp, value: float,
                    col: str = "temperature_2m_max", window: int = C.WINDOW_DAYS) -> float:
    """Share of historical days (same calendar window) colder than `value`, 0–100."""
    sel = history[_doy_distance(history.index.dayofyear.to_numpy(), d.dayofyear) <= window][col]
    sel = sel.dropna()
    return float((sel < value).mean() * 100) if len(sel) else float("nan")


def compare(fc: pd.DataFrame, history: pd.DataFrame) -> pd.DataFrame:
    """Forecast + normal + anomalies + percentile rank, one row per forecast day."""
    out = fc.join(climate_normal(history, fc.index))
    out["anomaly_max"] = out["temperature_2m_max"] - out["normal_max"]
    out["anomaly_min"] = out["temperature_2m_min"] - out["normal_min"]
    out["pct_rank_max"] = [percentile_rank(history, d, v)
                           for d, v in out["temperature_2m_max"].items()]
    if "weather_code" in out:
        out["sky"] = out["weather_code"].map(lambda c: WEATHER_CODES.get(int(c), "?")
                                             if pd.notna(c) else "?")
    return out


def summary(cmp: pd.DataFrame, label: str) -> dict:
    """Headline numbers for the README / dashboard KPI chips."""
    week_anom = float(cmp["anomaly_max"].mean())
    hot = cmp["temperature_2m_max"].idxmax()
    return {
        "city": label,
        "from": cmp.index.min().date().isoformat(), "to": cmp.index.max().date().isoformat(),
        "mean_anomaly_max": round(week_anom, 1),
        "verdict": verdict(week_anom),
        "warmest_day": hot.date().isoformat(),
        "warmest_max": round(float(cmp.loc[hot, "temperature_2m_max"]), 1),
        "coldest_min": round(float(cmp["temperature_2m_min"].min()), 1),
        "days_above_p90": int((cmp["temperature_2m_max"] > cmp["normal_max_p90"]).sum()),
        "days_below_p10": int((cmp["temperature_2m_max"] < cmp["normal_max_p10"]).sum()),
        "rain_total_mm": round(float(cmp["precipitation_sum"].sum()), 1),
        "rain_normal_mm": round(float(cmp["normal_precip"].sum()), 1),
    }


def verdict(anomaly: float) -> str:
    if anomaly >= 4:
        return "much warmer than normal"
    if anomaly >= 1.5:
        return "warmer than normal"
    if anomaly <= -4:
        return "much colder than normal"
    if anomaly <= -1.5:
        return "colder than normal"
    return "close to normal"
