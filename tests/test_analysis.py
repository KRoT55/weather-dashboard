import numpy as np
import pandas as pd
import pytest

from weather_dashboard import analysis, api


def test_doy_distance_wraps_year_end():
    assert analysis._doy_distance(np.array([365]), 1)[0] < 1.5  # Dec 31 ↔ Jan 1
    assert analysis._doy_distance(np.array([366]), 1)[0] < 1.5  # leap Dec 31 ↔ Jan 1
    assert analysis._doy_distance(np.array([10]), 3)[0] == 7


def test_climate_normal_matches_known_cycle(history):
    dates = pd.DatetimeIndex(["2026-01-15", "2026-07-15"])
    n = analysis.climate_normal(history, dates)
    assert n.loc["2026-01-15", "normal_max"] == pytest.approx(-1.6, abs=0.6)   # winter
    assert n.loc["2026-07-15", "normal_max"] == pytest.approx(21.6, abs=0.6)   # summer
    assert (n["normal_max_p10"] <= n["normal_max"]).all()
    assert (n["normal_max"] <= n["normal_max_p90"]).all()
    assert (n["n_days"] == 30 * 15).all()                                       # ±7 days × 30 yrs


def test_window_crosses_new_year(history):
    n = analysis.climate_normal(history, pd.DatetimeIndex(["2027-01-01"]))
    assert n["n_days"].iloc[0] >= 30 * 14                                       # Dec days included


def test_compare_and_summary(forecast_json, history):
    fc = api.parse_daily(forecast_json)
    cmp = analysis.compare(fc, history)
    assert np.allclose(cmp["anomaly_max"], cmp["temperature_2m_max"] - cmp["normal_max"])
    assert cmp["pct_rank_max"].between(0, 100).all()
    assert cmp["sky"].iloc[2] == "rain"
    s = analysis.summary(cmp, "Kyiv, Ukraine")
    assert s["warmest_max"] == 4.0 and s["warmest_day"] == "2027-01-01"
    assert s["coldest_min"] == -9.1
    assert s["rain_total_mm"] == 4.8
    assert s["verdict"] in {"much warmer than normal", "warmer than normal", "close to normal",
                            "colder than normal", "much colder than normal"}


def test_percentile_rank_extremes(history):
    d = pd.Timestamp("2026-07-15")
    assert analysis.percentile_rank(history, d, 100) == 100
    assert analysis.percentile_rank(history, d, -100) == 0


@pytest.mark.parametrize("a,v", [(5, "much warmer than normal"), (2, "warmer than normal"),
                                 (0, "close to normal"), (-2, "colder than normal"),
                                 (-5, "much colder than normal")])
def test_verdict(a, v):
    assert analysis.verdict(a) == v
