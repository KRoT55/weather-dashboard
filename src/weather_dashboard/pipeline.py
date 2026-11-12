"""Entry point.

    python -m weather_dashboard --city Kyiv            # one city: figures + summary
    python -m weather_dashboard --compare Kyiv Lviv Odesa
"""
from __future__ import annotations

import argparse
import json

from . import analysis, api, viz
from . import config as C


def run_city(name: str, gif: bool = True) -> tuple[api.Place, "object", dict]:
    place = api.geocode(name)
    fc = api.forecast(place)
    hist = api.archive(place)
    cmp = analysis.compare(fc, hist)
    s = analysis.summary(cmp, place.label)
    s["history_days"] = int(len(hist))
    out = C.FIGURES
    viz.cover_png(cmp, s, out / f"cover_{place.slug}.png")
    viz.anomaly_png(cmp, s, out / f"anomaly_{place.slug}.png")
    if gif:
        viz.cover_gif(cmp, s, out / f"cover_{place.slug}.gif")
    cmp.round(2).to_csv(C.REPORTS / f"forecast_vs_normal_{place.slug}.csv")
    return place, cmp, s


def update_readme(summaries: dict, readme=None) -> None:
    """Rewrite the block between the results markers in README.md with real numbers."""
    readme = readme or (C.ROOT / "README.md")
    if not readme.exists():
        return
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    text = readme.read_text(encoding="utf-8")
    if start not in text or end not in text:
        return
    first = next(iter(summaries.values()))
    rows = ["| City | Week vs normal | Verdict | Warmest | Coldest night | Days > p90 | Rain vs normal |",
            "|---|---:|---|---:|---:|---:|---:|"]
    for label, s in summaries.items():
        rows.append(f"| {label} | **{s['mean_anomaly_max']:+.1f} °C** | {s['verdict']} | "
                    f"{s['warmest_max']} °C | {s['coldest_min']} °C | {s['days_above_p90']} | "
                    f"{s['rain_total_mm']} / {s['rain_normal_mm']} mm |")
    block = "\n".join([
        start,
        f"*Run of `{first['from']}` → `{first['to']}`; history: "
        f"{first.get('history_days', 0):,} days of ERA5 per city.*",
        "", *rows, "",
        "![forecast vs normal](reports/figures/cover.png)",
        "![anomaly by day](reports/figures/anomaly_" + first["city"].split(",")[0].lower().replace(" ", "-") + ".png)",
        "![cities](reports/figures/cities.png)",
        end])
    a, b = text.index(start), text.index(end) + len(end)
    readme.write_text(text[:a] + block + text[b:], encoding="utf-8")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="weather_dashboard")
    ap.add_argument("--city", default=C.DEFAULT_CITIES[0])
    ap.add_argument("--compare", nargs="*", help="cities for the comparison chart")
    ap.add_argument("--no-gif", action="store_true")
    ap.add_argument("--no-readme", action="store_true", help="don't touch README.md")
    a = ap.parse_args(argv)

    summaries = {}
    place, cmp, s = run_city(a.city, gif=not a.no_gif)
    summaries[place.label] = s
    # README cover = main city
    for ext in ("png", "gif"):
        src = C.FIGURES / f"cover_{place.slug}.{ext}"
        if src.exists():
            (C.FIGURES / f"cover.{ext}").write_bytes(src.read_bytes())

    cities = a.compare if a.compare is not None else C.DEFAULT_CITIES
    if cities:
        results = {}
        for name in cities:
            p, c, sm = (place, cmp, s) if name.lower() == a.city.lower() else run_city(name, gif=False)
            results[p.label] = c
            summaries[p.label] = sm
        viz.cities_png(results, C.FIGURES / "cities.png")

    (C.REPORTS / "summary.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    if not a.no_readme:
        update_readme(summaries)
    for label, sm in summaries.items():
        print(f"{label:<22} {sm['mean_anomaly_max']:+.1f}°C vs normal · {sm['verdict']}"
              f" · warmest {sm['warmest_max']}°C · rain {sm['rain_total_mm']} mm")
    print(f"figures -> {C.FIGURES}")


if __name__ == "__main__":
    main()
