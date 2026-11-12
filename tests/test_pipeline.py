"""End-to-end run with the network replaced by fixtures (no API calls)."""
import json

from weather_dashboard import api, config, pipeline


def test_pipeline_offline(monkeypatch, tmp_path, geocode_json, forecast_json, history):
    monkeypatch.setattr(config, "FIGURES", tmp_path / "figures")
    monkeypatch.setattr(config, "REPORTS", tmp_path)
    config.FIGURES.mkdir()
    monkeypatch.setattr(api, "geocode",
                        lambda name: api.Place(name, "Ukraine", 50.45, 30.52, "Europe/Kyiv"))
    monkeypatch.setattr(api, "forecast", lambda place: api.parse_daily(forecast_json))
    monkeypatch.setattr(api, "archive", lambda place: history)

    pipeline.main(["--city", "Kyiv", "--compare", "Kyiv", "Lviv", "--no-gif", "--no-readme"])

    figs = {p.name for p in config.FIGURES.iterdir()}
    assert {"cover.png", "cover_kyiv.png", "anomaly_kyiv.png", "cities.png"} <= figs
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert set(summary) == {"Kyiv, Ukraine", "Lviv, Ukraine"}


def test_update_readme(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("intro\n<!-- results:start -->\nold\n<!-- results:end -->\nouter", encoding="utf-8")
    s = {"from": "2027-01-01", "to": "2027-01-07", "history_days": 10958, "city": "Kyiv, Ukraine",
         "mean_anomaly_max": 2.6, "verdict": "warmer than normal", "warmest_max": 4.0,
         "coldest_min": -9.1, "days_above_p90": 1, "rain_total_mm": 4.8, "rain_normal_mm": 8.1}
    pipeline.update_readme({"Kyiv, Ukraine": s}, readme)
    text = readme.read_text(encoding="utf-8")
    assert "\nold\n" not in text and "+2.6 °C" in text and text.endswith("outer")
