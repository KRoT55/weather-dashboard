import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def forecast_json():
    return json.loads((FIX / "forecast_sample.json").read_text(encoding="utf-8"))


@pytest.fixture
def geocode_json():
    return json.loads((FIX / "geocode_kyiv.json").read_text(encoding="utf-8"))


@pytest.fixture
def history():
    """Synthetic 30-year daily history with a known seasonal cycle (tests only):
    tmax = 10 - 12*cos(2π·doy/365), tmin = tmax - 8, no noise."""
    idx = pd.date_range("1995-01-01", "2024-12-31", freq="D")
    doy = idx.dayofyear.to_numpy()
    tmax = 10 - 12 * np.cos(2 * np.pi * doy / 365.25)
    return pd.DataFrame({"temperature_2m_max": tmax, "temperature_2m_min": tmax - 8,
                         "precipitation_sum": np.full(len(idx), 1.5)}, index=idx)
