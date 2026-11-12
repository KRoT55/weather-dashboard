import pytest

from weather_dashboard import api


def test_parse_place(geocode_json):
    p = api.parse_place(geocode_json, "Kyiv")
    assert p.label == "Kyiv, Ukraine"
    assert p.slug == "kyiv"
    assert p.timezone == "Europe/Kyiv"


def test_parse_place_not_found():
    with pytest.raises(ValueError, match="not found"):
        api.parse_place({"generationtime_ms": 0.1}, "Atlantis")


def test_parse_daily(forecast_json):
    df = api.parse_daily(forecast_json)
    assert len(df) == 7
    assert df.index.is_monotonic_increasing
    assert {"temperature_2m_max", "weather_code"} <= set(df.columns)


def test_parse_daily_missing():
    with pytest.raises(ValueError):
        api.parse_daily({"hourly": {}})
