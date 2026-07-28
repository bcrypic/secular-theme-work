#!/usr/bin/env python3
"""Build the USD equal-weight global-defense index and market diagnostics."""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
PROCESSED = ROOT / "processed"
START = "2021-01-01"
END = "2026-07-25"
BREAKOUT = "2022-02-24"

CONSTITUENTS = {
    "LHX": {"name": "L3Harris Technologies", "currency": "USD", "fx": None, "scale": 1.0},
    "LMT": {"name": "Lockheed Martin", "currency": "USD", "fx": None, "scale": 1.0},
    "RTX": {"name": "RTX", "currency": "USD", "fx": None, "scale": 1.0},
    "GD": {"name": "General Dynamics", "currency": "USD", "fx": None, "scale": 1.0},
    "BA.L": {"name": "BAE Systems", "currency": "GBP", "fx": "GBPUSD=X", "scale": 0.01},
    "RHM.DE": {"name": "Rheinmetall", "currency": "EUR", "fx": "EURUSD=X", "scale": 1.0},
    "SAAB-B.ST": {"name": "Saab", "currency": "SEK", "fx": "SEK=X", "scale": 1.0},
    "HO.PA": {"name": "Thales", "currency": "EUR", "fx": "EURUSD=X", "scale": 1.0},
    "012450.KS": {"name": "Hanwha Aerospace", "currency": "KRW", "fx": "KRW=X", "scale": 1.0},
    "042660.KS": {"name": "Hanwha Ocean", "currency": "KRW", "fx": "KRW=X", "scale": 1.0},
    "7011.T": {"name": "Mitsubishi Heavy Industries", "currency": "JPY", "fx": "JPY=X", "scale": 1.0},
}
BENCHMARK = "ACWI"
RECIPROCAL_FX = {"SEK=X", "KRW=X", "JPY=X"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def download(symbol: str) -> pd.DataFrame:
    frame = yf.download(symbol, start=START, end=END, auto_adjust=False, progress=False)
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    if frame.empty or "Adj Close" not in frame:
        raise RuntimeError(f"No adjusted-close history for {symbol}")
    frame.index = pd.to_datetime(frame.index).tz_localize(None)
    return frame


def max_drawdown(series: pd.Series) -> float:
    return float((series / series.cummax() - 1).min())


def write_svg_chart(frame: pd.DataFrame, path: Path) -> None:
    width, height = 1120, 540
    left, right, top, bottom = 72, 24, 76, 64
    plot_w, plot_h = width - left - right, height - top - bottom
    y_min = float(frame.min().min()) * 0.95
    y_max = float(frame.max().max()) * 1.05
    x0, x1 = frame.index.min(), frame.index.max()

    def x(date: pd.Timestamp) -> float:
        return left + (date - x0).days / max((x1 - x0).days, 1) * plot_w

    def y(value: float) -> float:
        return top + (y_max - value) / max(y_max - y_min, 1e-9) * plot_h

    def points(series: pd.Series) -> str:
        return " ".join(f"{x(date):.1f},{y(float(value)):.1f}" for date, value in series.dropna().items())

    grid = []
    for value in np.linspace(y_min, y_max, 6):
        ypos = y(float(value))
        grid.append(f'<line x1="{left}" y1="{ypos:.1f}" x2="{width-right}" y2="{ypos:.1f}" class="grid"/>')
        grid.append(f'<text x="{left-10}" y="{ypos+4:.1f}" text-anchor="end" class="axis">{value:.0f}</text>')
    years = range(x0.year, x1.year + 1)
    xlabels = []
    for year in years:
        date = pd.Timestamp(f"{year}-01-01")
        if x0 <= date <= x1:
            xpos = x(date)
            xlabels.append(f'<text x="{xpos:.1f}" y="{height-30}" text-anchor="middle" class="axis">{year}</text>')
    breakout = pd.Timestamp(BREAKOUT)
    bx = x(breakout)
    stress = pd.Timestamp("2026-03-02")
    sx = x(stress)
    nato_floor = pd.Timestamp("2025-06-25")
    nx = x(nato_floor)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Global defense equal-weight index versus ACWI">
<style>.bg{{fill:#fff}}.precondition{{fill:#f4f6f7}}.validation{{fill:#eef7f2}}.stress{{fill:#fff1ed}}.grid{{stroke:#dce3e7;stroke-width:1}}.axis{{fill:#687783;font:12px Arial}}.title{{fill:#17212b;font:bold 20px Arial}}.subtitle{{fill:#687783;font:12px Arial}}.phase{{fill:#4f606d;font:bold 11px Arial;letter-spacing:.7px}}.defense{{fill:none;stroke:#1769aa;stroke-width:3}}.acwi{{fill:none;stroke:#7b8790;stroke-width:2}}.breakout{{stroke:#b96a16;stroke-width:1.5;stroke-dasharray:6 5}}.floor{{stroke:#237052;stroke-width:1.3;stroke-dasharray:4 4}}.warning{{stroke:#a83a3a;stroke-width:1.5;stroke-dasharray:5 4}}.label{{fill:#8d5314;font:bold 11px Arial}}.floor-label{{fill:#237052;font:bold 11px Arial}}.warning-label{{fill:#a83a3a;font:bold 11px Arial}}.legend{{fill:#17212b;font:12px Arial}}</style>
<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/><text x="{left}" y="25" class="title">Global Defense Equal-Weight Index vs. ACWI</text><text x="{left}" y="43" class="subtitle">USD-adjusted; daily rebalanced; normalized to 100 on the first session at/after 24 Feb. 2022</text>
<rect x="{left}" y="{top}" width="{bx-left:.1f}" height="{plot_h}" class="precondition"/><rect x="{bx:.1f}" y="{top}" width="{sx-bx:.1f}" height="{plot_h}" class="validation"/><rect x="{sx:.1f}" y="{top}" width="{width-right-sx:.1f}" height="{plot_h}" class="stress"/>
<text x="{(left+bx)/2:.1f}" y="{top-8}" text-anchor="middle" class="phase">PRECONDITION</text><text x="{(bx+sx)/2:.1f}" y="{top-8}" text-anchor="middle" class="phase">VALIDATION</text><text x="{(sx+width-right)/2:.1f}" y="{top-8}" text-anchor="middle" class="phase">THESIS STRESS</text>
{''.join(grid)}{''.join(xlabels)}<line x1="{bx:.1f}" y1="{top}" x2="{bx:.1f}" y2="{height-bottom}" class="breakout"/><text x="{bx+7:.1f}" y="{top+17}" class="label">24 Feb. 2022 breakout</text><line x1="{nx:.1f}" y1="{top}" x2="{nx:.1f}" y2="{height-bottom}" class="floor"/><text x="{nx-7:.1f}" y="{top+34}" text-anchor="end" class="floor-label">NATO raises long-run floor</text><line x1="{sx:.1f}" y1="{top}" x2="{sx:.1f}" y2="{height-bottom}" class="warning"/><text x="{sx-7:.1f}" y="{top+17}" text-anchor="end" class="warning-label">Current -22.7% drawdown begins</text>
<polyline points="{points(frame.iloc[:,0])}" class="defense"/><polyline points="{points(frame.iloc[:,1])}" class="acwi"/>
<line x1="{width-310}" y1="24" x2="{width-282}" y2="24" class="defense"/><text x="{width-274}" y="28" class="legend">Global defense EW</text><line x1="{width-150}" y1="24" x2="{width-122}" y2="24" class="acwi"/><text x="{width-114}" y="28" class="legend">ACWI</text></svg>'''
    path.write_text(svg, encoding="utf-8")


def write_raw(symbol: str, frame: pd.DataFrame, retrieved: str) -> dict:
    safe = symbol.replace("=", "_").replace("^", "_").replace(".", "_")
    path = RAW / f"{safe}.csv"
    frame.to_csv(path, index_label="Date")
    return {
        "symbol": symbol, "path": str(path.relative_to(ROOT)), "sha256": sha256(path),
        "rows": len(frame), "first": str(frame.index.min().date()),
        "last": str(frame.index.max().date()), "retrieved_at": retrieved,
    }


def update_event_returns(index: pd.Series, benchmark: pd.Series) -> None:
    path = ROOT / "events.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
        fields = handle.seek(0) or next(csv.reader(handle), [])
    if not rows:
        return
    fields = list(rows[0].keys())
    aligned = pd.concat([index.rename("anchor"), benchmark.rename("benchmark")], axis=1).ffill().dropna()
    for row in rows:
        try:
            target = pd.Timestamp(row["event_date"])
        except (ValueError, TypeError):
            continue
        eligible = aligned.index[aligned.index >= target]
        if len(eligible) == 0:
            continue
        start_date = eligible[0]
        start_pos = aligned.index.get_loc(start_date)
        for window, field in ((1, "price_response_1d"), (10, "price_response_10d"), (20, "price_response_20d")):
            end_pos = min(start_pos + window, len(aligned) - 1)
            row[field] = f"{aligned.iloc[end_pos]['anchor'] / aligned.iloc[start_pos]['anchor'] - 1:.4f}"
        end_pos = min(start_pos + 10, len(aligned) - 1)
        anchor_ret = aligned.iloc[end_pos]["anchor"] / aligned.iloc[start_pos]["anchor"] - 1
        bench_ret = aligned.iloc[end_pos]["benchmark"] / aligned.iloc[start_pos]["benchmark"] - 1
        row["benchmark_relative_10d"] = f"{(1 + anchor_ret) / (1 + bench_ret) - 1:.4f}"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    RAW.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    retrieved = datetime.now(UTC).isoformat()
    symbols = list(CONSTITUENTS) + sorted({v["fx"] for v in CONSTITUENTS.values() if v["fx"]}) + [BENCHMARK]
    frames = {symbol: download(symbol) for symbol in symbols}
    raw_manifest = [write_raw(symbol, frame, retrieved) for symbol, frame in frames.items()]

    union = frames[BENCHMARK].index
    for frame in frames.values():
        union = union.union(frame.index)
    union = union.sort_values()

    usd_prices: dict[str, pd.Series] = {}
    for symbol, spec in CONSTITUENTS.items():
        local = frames[symbol]["Adj Close"].reindex(union).ffill(limit=5) * spec["scale"]
        if spec["fx"] is None:
            usd = local
        else:
            fx = frames[spec["fx"]]["Adj Close"].reindex(union).ffill(limit=5)
            usd = local / fx if spec["fx"] in RECIPROCAL_FX else local * fx
        usd_prices[symbol] = usd.rename(symbol)

    prices = pd.concat(usd_prices.values(), axis=1).dropna()
    returns = prices.pct_change(fill_method=None).dropna(how="all").fillna(0.0)
    equal_weight_return = returns.mean(axis=1)
    defense_index = (1 + equal_weight_return).cumprod() * 100
    benchmark_price = frames[BENCHMARK]["Adj Close"].reindex(defense_index.index).ffill(limit=5).dropna()
    defense_index = defense_index.reindex(benchmark_price.index)
    benchmark_index = benchmark_price / benchmark_price.iloc[0] * 100

    prices.to_csv(PROCESSED / "constituent_usd_adjusted_prices.csv", index_label="Date")
    returns.to_csv(PROCESSED / "constituent_usd_daily_returns.csv", index_label="Date")
    pd.concat([defense_index.rename("Global_Defense_EW_USD"), benchmark_index.rename("ACWI")], axis=1).to_csv(
        PROCESSED / "global_defense_index.csv", index_label="Date"
    )

    breakout_date = defense_index.index[defense_index.index >= pd.Timestamp(BREAKOUT)][0]
    cycle = defense_index.loc[breakout_date:]
    bench_cycle = benchmark_index.loc[breakout_date:]
    total = float(cycle.iloc[-1] / cycle.iloc[0] - 1)
    bench_total = float(bench_cycle.iloc[-1] / bench_cycle.iloc[0] - 1)
    daily = cycle.pct_change().dropna()
    metrics = {
        "breakout_session": str(breakout_date.date()),
        "as_of": str(cycle.index[-1].date()),
        "index_return": total,
        "acwi_return": bench_total,
        "relative_return": (1 + total) / (1 + bench_total) - 1,
        "annualized_return": float((1 + total) ** (252 / max(len(daily), 1)) - 1),
        "annualized_volatility": float(daily.std(ddof=1) * np.sqrt(252)),
        "sharpe_0rf": float(daily.mean() / daily.std(ddof=1) * np.sqrt(252)),
        "maximum_drawdown": max_drawdown(cycle),
        "constituents": len(CONSTITUENTS),
        "method": "Daily rebalanced equal weight of USD-converted adjusted-close returns",
    }
    (PROCESSED / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    running_high = defense_index.cummax()
    dd = defense_index / running_high - 1
    candidates = []
    in_drawdown = False
    peak_date = trough_date = None
    trough_value = 0.0
    for date, value in dd.items():
        if value <= -0.10 and not in_drawdown:
            in_drawdown = True
            peak_date = defense_index.loc[:date].idxmax()
            trough_date, trough_value = date, value
        elif in_drawdown and value < trough_value:
            trough_date, trough_value = date, value
        elif in_drawdown and value >= -0.02:
            candidates.append({"peak": str(peak_date.date()), "trough": str(trough_date.date()),
                               "recovery": str(date.date()), "drawdown": float(trough_value)})
            in_drawdown = False
    if in_drawdown:
        candidates.append({"peak": str(peak_date.date()), "trough": str(trough_date.date()),
                           "recovery": "unrecovered", "drawdown": float(trough_value)})
    pd.DataFrame(candidates).to_csv(PROCESSED / "drawdown_candidates.csv", index=False)

    normalized = pd.concat([defense_index, benchmark_index], axis=1).loc["2021-06-01":]
    normalized = normalized / normalized.loc[normalized.index >= pd.Timestamp(BREAKOUT)].iloc[0] * 100
    write_svg_chart(normalized, PROCESSED / "defense_index_chart.svg")

    metadata = {
        "retrieved_at": retrieved, "requested_start": START, "requested_end_exclusive": END,
        "constituents": CONSTITUENTS, "benchmark": BENCHMARK, "raw_files": raw_manifest,
        "calendar": "Union of source trading dates; adjusted prices and FX forward-filled up to five days",
        "currency_method": "Convert adjusted local prices to USD before returns; BA.L converted from GBp to GBP",
        "weighting": "Equal weight rebalanced each available index date",
        "limitations": [
            "Non-synchronous market closes create timing noise in daily relative returns.",
            "Forward-filled local prices can leave FX-only changes on local-market holidays.",
            "Equal weighting is a research proxy, not a tradable total-return benchmark after taxes and costs.",
        ],
    }
    (RAW / "download_manifest.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    update_event_returns(defense_index, benchmark_index)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
