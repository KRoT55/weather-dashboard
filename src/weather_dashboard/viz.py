"""All project charts, always through pstyle (KRoT55 Terminal style)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.colors import to_rgba
from matplotlib.patches import Rectangle

import pstyle
from pstyle import palette as P

from . import config as C

PROJECT = "weather-dashboard"
SOURCE = "Open-Meteo (forecast, ERA5 archive 1995–2024)"
C_FC_MAX, C_NORMAL, C_FC_MIN = P.SERIES[0], P.SERIES[1], P.SERIES[2]
WARM, COLD = P.DIVERGING[-2], P.DIVERGING[1]


def _ticklabels(idx: pd.DatetimeIndex) -> list[str]:
    return [d.strftime("%a %d") for d in idx]


def _kpis(s: dict) -> list[tuple[str, str]]:
    return [(f"{s['mean_anomaly_max']:+.1f}°", "vs normal"),
            (f"{s['warmest_max']:.0f}°", "warmest"),
            (f"{s['rain_total_mm']:.0f}mm", "rain")]


def _band(ax, x, cmp):
    ax.fill_between(x, cmp["normal_max_p10"], cmp["normal_max_p90"], color=C_NORMAL,
                    alpha=0.10, lw=0, zorder=1)
    ax.text(x[0] + 0.05, cmp["normal_max_p90"].iloc[0], " normal range (p10–p90)",
            color=C_NORMAL, fontsize=8.5, va="bottom", family=P.FONT, alpha=0.9)


def _title(s: dict) -> tuple[str, str]:
    return (f"{s['city'].split(',')[0]} · next 7 days",
            f"daily max vs 30-year normal · {s['from']} → {s['to']} · {s['verdict']}")


def cover_png(cmp: pd.DataFrame, s: dict, path: Path) -> Path:
    title, sub = _title(s)
    fig, ax = pstyle.figure(title, sub, source=SOURCE, project=PROJECT, kpis=_kpis(s),
                            command=f"python -m weather_dashboard --city \"{s['city'].split(',')[0]}\"")
    x = np.arange(len(cmp))
    _band(ax, x, cmp)
    ax.plot(x, cmp["temperature_2m_max"], color=C_FC_MAX, label="Forecast max", lw=2.6)
    ax.plot(x, cmp["normal_max"], color=C_NORMAL, label="Normal max", lw=2, ls=(0, (4, 3)))
    ax.plot(x, cmp["temperature_2m_min"], color=C_FC_MIN, label="Forecast min", lw=2)
    ax.set_xlim(-0.2, len(x) - 1 + 1.6)
    pstyle.glow(ax)
    pstyle.label_ends(ax, fmt="{:.0f}°")
    ax.set_xticks(x, _ticklabels(cmp.index))
    ax.set_ylabel("°C")
    pstyle.save(fig, path)
    return path


def cover_gif(cmp: pd.DataFrame, s: dict, path: Path) -> Path:
    title, sub = _title(s)
    x = np.arange(len(cmp))

    def setup(ax):
        _band(ax, x, cmp)
        ax.set_xticks(x, _ticklabels(cmp.index))
        ax.set_ylabel("°C")
        lo = min(cmp["temperature_2m_min"].min(), cmp["normal_max_p10"].min())
        hi = max(cmp["temperature_2m_max"].max(), cmp["normal_max_p90"].max())
        pad = (hi - lo) * 0.1
        ax.set_ylim(lo - pad, hi + pad)

    pstyle.animate_lines(
        x, {"Forecast max": cmp["temperature_2m_max"].to_numpy(),
            "Normal max": cmp["normal_max"].to_numpy(),
            "Forecast min": cmp["temperature_2m_min"].to_numpy()},
        title, sub, source=SOURCE, project=PROJECT, kpis=_kpis(s), path=path, fmt="{:.0f}°",
        command=f"python -m weather_dashboard --city \"{s['city'].split(',')[0]}\"",
        styles={"Normal max": {"ls": (0, (4, 3)), "lw": 2}}, setup=setup)
    return path


def anomaly_png(cmp: pd.DataFrame, s: dict, path: Path) -> Path:
    """Daily max anomaly as segmented terminal bars: warm up, cold down."""
    fig, ax = pstyle.figure(f"{s['city'].split(',')[0]} · anomaly by day",
                            "forecast daily max minus 30-year normal, °C", source=SOURCE,
                            project=PROJECT,
                            kpis=[(str(s["days_above_p90"]), "days > p90"),
                                  (str(s["days_below_p10"]), "days < p10")],
                            command="python -m weather_dashboard --anomaly")
    a = cmp["anomaly_max"].to_numpy()
    lim = max(2.0, np.abs(a).max() * 1.3)
    seg = lim / 10
    for i, v in enumerate(a):
        c = WARM if v >= 0 else COLD
        k = 0
        while k < abs(v) / seg:
            h = seg * 0.72 * min(1, abs(v) / seg - k)
            y0 = k * seg if v >= 0 else -k * seg - h
            ax.add_patch(Rectangle((i - 0.3, y0), 0.6, h, color=c, alpha=0.6 + 0.4 * k * seg / lim,
                                   zorder=3))
            k += 1
        ax.text(i, v + (seg * 0.6 if v >= 0 else -seg * 0.6), f"{v:+.1f}°", ha="center",
                va="bottom" if v >= 0 else "top", fontsize=10, fontweight="bold", color=P.INK,
                family=P.FONT)
    ax.axhline(0, color=P.INK2, lw=1)
    ax.set_xlim(-0.6, len(a) - 0.4)
    ax.set_ylim(-lim, lim)
    ax.set_xticks(range(len(a)), _ticklabels(cmp.index))
    ax.set_ylabel("°C vs normal")
    ax.grid(axis="x", visible=False)
    pstyle.save(fig, path)
    return path


def cities_png(results: dict[str, pd.DataFrame], path: Path) -> Path:
    """Anomaly lines for several cities on one axis (≤ 8 series)."""
    first = next(iter(results.values()))
    fig, ax = pstyle.figure("Ukraine · this week vs normal",
                            "forecast daily max minus 30-year normal, °C", source=SOURCE,
                            project=PROJECT, command="python -m weather_dashboard --compare")
    x = np.arange(len(first))
    for city, cmp in results.items():
        ax.plot(x, cmp["anomaly_max"].to_numpy(), label=city.split(",")[0], marker="o", ms=5)
    ax.axhline(0, color=P.INK2, lw=1)
    ax.set_xlim(-0.2, len(x) - 1 + 1.6)
    pstyle.glow(ax)
    pstyle.label_ends(ax, fmt="{:+.1f}°")
    ax.set_xticks(x, _ticklabels(first.index))
    ax.set_ylabel("°C vs normal")
    pstyle.save(fig, path)
    return path


def forecast_plotly(cmp: pd.DataFrame, s: dict) -> go.Figure:
    """Interactive version for the Streamlit app."""
    pstyle.use()
    x = cmp.index
    r, g, b = (int(c * 255) for c in to_rgba(C_NORMAL)[:3])
    fig = go.Figure()
    fig.add_scatter(x=x, y=cmp["normal_max_p90"], mode="lines", line=dict(width=0),
                    hoverinfo="skip", showlegend=False)
    fig.add_scatter(x=x, y=cmp["normal_max_p10"], mode="lines", line=dict(width=0),
                    fill="tonexty", fillcolor=f"rgba({r},{g},{b},0.12)",
                    name="Normal range p10–p90", hoverinfo="skip")
    fig.add_scatter(x=x, y=cmp["temperature_2m_max"], name="Forecast max", mode="lines+markers",
                    line=dict(color=C_FC_MAX), customdata=cmp[["sky", "pct_rank_max"]],
                    hovertemplate="%{y:.1f}°C · %{customdata[0]}<br>warmer than "
                                  "%{customdata[1]:.0f}% of past years<extra></extra>")
    fig.add_scatter(x=x, y=cmp["normal_max"], name="Normal max", mode="lines",
                    line=dict(color=C_NORMAL, dash="dash"),
                    hovertemplate="normal %{y:.1f}°C<extra></extra>")
    fig.add_scatter(x=x, y=cmp["temperature_2m_min"], name="Forecast min", mode="lines+markers",
                    line=dict(color=C_FC_MIN), hovertemplate="%{y:.1f}°C<extra></extra>")
    title, sub = _title(s)
    pstyle.brand(fig, title, sub, source=SOURCE, project=PROJECT, kpis=_kpis(s),
                 command=f"streamlit run app/app.py  # {s['city'].split(',')[0]}")
    fig.update_yaxes(title_text="°C")
    fig.update_xaxes(tickformat="%a %d", dtick=86400000)
    return fig
