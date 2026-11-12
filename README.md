<p align="center"><img src="reports/figures/cover.gif" width="100%" alt="weather-dashboard cover: 7-day forecast vs 30-year normal"></p>

# weather-dashboard

> A 7-day forecast for any city that answers the question a plain forecast can't:
> **is this week actually unusual?** — every day is compared with 30 years of climate history (1995–2024).

![python](https://img.shields.io/badge/python-3.10+-0aac23?style=flat-square&labelColor=07110a) ![tests](https://img.shields.io/badge/tests-16_passing-0aac23?style=flat-square&labelColor=07110a) ![streamlit](https://img.shields.io/badge/streamlit-dashboard-0aac23?style=flat-square&labelColor=07110a&logo=streamlit&logoColor=39ff88) ![portfolio](https://img.shields.io/badge/%3EK55-portfolio-39ff88?style=flat-square&labelColor=07110a)

**Live demo:** _coming soon (Streamlit Community Cloud)_ · **Part of:** [KRoT55 portfolio](https://github.com/KRoT55)

---

## 🎯 Goal
"+3 °C on Saturday" means nothing on its own — in July it's a cold snap, in January it's a thaw.
People (and anyone planning outdoor work, heating or travel) want to know whether the coming week is
**normal for this place and this time of year**. This project puts the forecast and the local
climate normal on one chart and turns the difference into a one-line verdict.

## 🧩 Task
- **Input:** a city name.
- **Output:** a dashboard and README-ready charts — 7-day forecast (max/min, rain, wind, sky),
  the 30-year normal for the same calendar days with a p10–p90 range, daily anomalies, and a verdict
  ("warmer than normal", …).
- **Success metric:** for any city the pipeline runs end-to-end in one command, the comparison is
  reproducible from cached raw data, and the analysis is covered by tests that don't need the network.

## 📦 Data
| Source | What | Size | License |
|---|---|---|---|
| [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api) | city → lat/lon, timezone | 1 row | CC BY 4.0 |
| [Open-Meteo Forecast API](https://open-meteo.com/en/docs) | 7 days: max/min °C, rain, rain chance, wind, weather code | 7 rows | CC BY 4.0 |
| [Open-Meteo Historical API (ERA5)](https://open-meteo.com/en/docs/historical-weather-api) | daily max/min °C, rain, 1995–2024 | ~10 950 rows per city | CC BY 4.0 |

No API key needed. Raw responses are cached as JSON in `data/raw/` (forecast for 3 h, history forever),
so reruns are fast and reproducible. ERA5 is a reanalysis on a ~25 km grid — it describes the area
around the city, not a single weather station (see *Why this way*).

## 🛠 Implementation
```
city ─► geocode ─► forecast (7 d) ──────────────┐
                 └► ERA5 archive (1995–2024) ─► climate normal per calendar day
                                                 (±7-day window, mean, p10, p90)
                                                         │
                                   compare: anomaly, percentile rank, verdict
                                                         │
             ┌──────────────── figures (pstyle) ─────────┼──────── Streamlit app ────────┐
             cover.png / cover.gif · anomaly · cities    summary.json · CSV · README table
```

| Module | Responsibility |
|---|---|
| `api.py` | Open-Meteo client with JSON cache, retries, parsing into tidy DataFrames |
| `analysis.py` | climate normal (circular day-of-year window), anomalies, percentile rank, verdict |
| `viz.py` | all charts through [pstyle](https://github.com/KRoT55/pstyle) — static, animated GIF, Plotly |
| `pipeline.py` | CLI: one city or several, writes figures, CSV, `summary.json`, updates this README |
| `app/app.py` | Streamlit dashboard: city search, KPI cards, interactive chart, daily table |

## 🤔 Why this way
| Decision | Alternatives | Why |
|---|---|---|
| Open-Meteo | OpenWeatherMap, NOAA, Meteostat | free, no key, forecast **and** 80+ years of history from one provider with the same variables |
| ERA5 reanalysis for the normal | station records | no gaps, same grid as the forecast model's scale, available for any point on Earth |
| 1995–2024, ±7-day window | single calendar day; 1991–2020 WMO period | one day × 30 years = 30 values (noisy); ±7 days gives ~450 per day. The latest 30 complete years reflect the current, warmer climate |
| p10–p90 band + percentile rank | mean only | "+2 °C" is only meaningful against how much that day normally varies |
| Day-of-year distance with period 365.25 | calendar month | no month-edge jumps; Dec 31 ↔ Jan 1 counts as neighbours in leap and non-leap years |
| Streamlit | Dash, FastAPI + JS | a deployable dashboard in ~70 lines; free hosting with a public link |
| Tests with fixtures + monkeypatched API | live API tests | CI stays green offline; network behaviour is isolated in `api.py` |

Full log: [docs/DECISIONS.md](docs/DECISIONS.md).

## 📊 Results
Filled in automatically by `python -m weather_dashboard` from real API data:

<!-- results:start -->
_Run the pipeline to generate the results table and charts._
<!-- results:end -->

## 🚀 Run it
```bash
git clone https://github.com/KRoT55/weather-dashboard && cd weather-dashboard
python -m venv .venv
.venv\Scripts\activate                 # Windows  (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
pip install -e .

python -m weather_dashboard --city Kyiv --compare Kyiv Lviv Odesa
streamlit run app/app.py               # dashboard at http://localhost:8501
pytest -q                              # 16 tests, no network needed
```
First run downloads ~30 years of history per city (a few seconds each), later runs use the cache.

## 📁 Layout
```
src/weather_dashboard/   api · analysis · viz · pipeline      app/       Streamlit dashboard
tests/                   unit + offline end-to-end tests     reports/   figures, CSV, summary.json
data/raw/                cached API responses (not in git)   docs/      decision log
```

## 🔭 Next steps
- Deploy to Streamlit Community Cloud and put the link at the top.
- Hourly view for the next 48 h; "feels like" temperature.
- Record each forecast and score it against what actually happened (forecast skill by lead time).
- Trend line: how this calendar week has warmed since 1950.

## 💡 What I learned
- A forecast becomes information only next to a baseline; the p10–p90 band does more than the mean.
- Day-of-year windows need circular distance, or the New Year week silently loses half its history.
- Caching raw responses first and parsing second makes an API project testable and reproducible.

---
<sub>Charts styled with [pstyle](https://github.com/KRoT55/pstyle) · data © Open-Meteo, CC BY 4.0 · built by <a href="https://github.com/KRoT55">KRoT55</a></sub>
