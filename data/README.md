# Data

Not committed. The pipeline downloads and caches Open-Meteo responses here on first run:

- `raw/<hash>.json` — one file per API request (geocoding, forecast, ERA5 archive).
  Forecast files are refreshed after 3 hours; history files are reused forever.

Source: [Open-Meteo](https://open-meteo.com) · License: CC BY 4.0.
