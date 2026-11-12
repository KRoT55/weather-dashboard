"""Streamlit dashboard: `streamlit run app/app.py`."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from weather_dashboard import analysis, api, viz  # noqa: E402
from weather_dashboard import config as C  # noqa: E402

st.set_page_config(page_title="weather-dashboard · KRoT55", page_icon="🌡️", layout="wide")
st.markdown(
    """<style>
    .stApp {background:#07110a; color:#d7ffe4; font-family:'JetBrains Mono',monospace;}
    h1,h2,h3 {color:#39ff88 !important; font-family:'JetBrains Mono',monospace;}
    [data-testid="stMetricValue"] {color:#39ff88; font-family:'JetBrains Mono',monospace;}
    </style>""", unsafe_allow_html=True)

st.markdown("### `krot55@portfolio:~$` weather-dashboard")
st.caption("7-day forecast compared with the 30-year climate normal (1995–2024) · data: Open-Meteo")

city = st.text_input("City", value=C.DEFAULT_CITIES[0])


@st.cache_data(ttl=3 * 3600, show_spinner="> fetching forecast and 30 years of history…")
def load(name: str):
    place = api.geocode(name)
    cmp = analysis.compare(api.forecast(place), api.archive(place))
    return place, cmp, analysis.summary(cmp, place.label)


try:
    place, cmp, s = load(city)
except ValueError as e:
    st.error(f"{e}. Check the spelling or try a bigger city nearby.")
    st.stop()
except Exception as e:  # network / API
    st.error(f"Open-Meteo did not answer ({e.__class__.__name__}). Try again in a minute.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Week vs normal", f"{s['mean_anomaly_max']:+.1f} °C", s["verdict"], delta_color="off")
c2.metric("Warmest day", f"{s['warmest_max']:.1f} °C", s["warmest_day"], delta_color="off")
c3.metric("Coldest night", f"{s['coldest_min']:.1f} °C")
c4.metric("Rain, 7 days", f"{s['rain_total_mm']:.0f} mm", f"normal {s['rain_normal_mm']:.0f} mm",
          delta_color="off")

st.plotly_chart(viz.forecast_plotly(cmp, s), use_container_width=True)

table = cmp[["sky", "temperature_2m_max", "normal_max", "anomaly_max", "pct_rank_max",
             "temperature_2m_min", "precipitation_sum", "precipitation_probability_max",
             "wind_speed_10m_max"]].copy()
table.index = table.index.strftime("%a %d %b")
table.columns = ["sky", "max °C", "normal max °C", "anomaly °C", "warmer than % of years",
                 "min °C", "rain mm", "rain chance %", "wind km/h"]
st.dataframe(table.round(1), use_container_width=True)
st.caption(f"{place.label} · {place.latitude:.2f}, {place.longitude:.2f} · built by "
           "[KRoT55](https://github.com/KRoT55) · charts: pstyle")
