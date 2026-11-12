# Decision log

## 001 — Data provider: Open-Meteo
- **Context:** need a 7-day forecast and a long daily history for any city, free, scriptable.
- **Options:** OpenWeatherMap (key, history is paid), NOAA GHCN (stations only, gaps), Meteostat (stations), Open-Meteo.
- **Decision:** Open-Meteo forecast + Historical (ERA5) API.
- **Why:** no key, generous limits, the same variable names for forecast and history, global coverage.
- **Trade-offs:** ERA5 is gridded (~25 km), so it smooths local effects (urban heat, coastlines).

## 002 — Climate normal: 1995–2024, ±7-day window
- **Context:** one calendar day over 30 years gives only 30 values — percentiles from that are noisy.
- **Options:** single day; calendar month; moving window.
- **Decision:** all days within ±7 calendar days of the target, over the 30 most recent complete years (~450 values).
- **Why:** stable mean and p10/p90 while staying specific to the season. Recent 30 years instead of the WMO 1991–2020 period, because the question is "unusual compared with today's climate".
- **Trade-offs:** a 15-day window slightly flattens the fastest seasonal change (spring/autumn) — the error is a few tenths of a degree.

## 003 — Circular day-of-year distance with period 365.25
- **Context:** a naive |doy₁ − doy₂| treats Dec 31 and Jan 1 as 364 days apart; New Year windows lost half their data.
- **Decision:** distance = min(d, 365.25 − d).
- **Why:** correct wrap for leap and non-leap years without date arithmetic per row. Covered by `test_window_crosses_new_year`.

## 004 — Cache raw JSON, parse separately
- **Context:** the archive request is the slow part; tests must not hit the network.
- **Decision:** `api._get` stores every response in `data/raw/<hash>.json` (forecast expires after 3 h); parsing functions take plain dicts.
- **Why:** reproducible reruns, fast development, parsing tested with fixtures.

## 005 — README results are generated, not typed
- **Context:** numbers pasted by hand go stale and can be wrong.
- **Decision:** the pipeline rewrites the block between `<!-- results:start -->` and `<!-- results:end -->` from `summary.json`.
- **Why:** the README always matches the last real run.
