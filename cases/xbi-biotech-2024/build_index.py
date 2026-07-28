#!/usr/bin/env python3
"""Build the XBI market-expression dataset and annotated chart."""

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
START = "2022-01-01"
END = "2026-07-26"
THEME_START = pd.Timestamp("2024-01-02")
BREAKOUT = pd.Timestamp("2025-08-22")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(symbol: str) -> pd.DataFrame:
    frame = yf.download(symbol, start=START, end=END, auto_adjust=False, progress=False)
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame.index = pd.to_datetime(frame.index).tz_localize(None)
    return frame


def response(series: pd.Series, date: pd.Timestamp, days: int) -> float | None:
    eligible = series.index[series.index >= date]
    if not len(eligible):
        return None
    start = eligible[0]
    loc = series.index.get_loc(start)
    end = min(loc + days, len(series) - 1)
    if end <= loc:
        return None
    return float(series.iloc[end] / series.iloc[loc] - 1)


def update_event_returns(xbi: pd.Series, spy: pd.Series) -> None:
    path = ROOT / "events.csv"
    if not path.exists():
        return
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        fields = reader.fieldnames or []
    if not rows:
        return
    for row in rows:
        if row.get("contemporaneous") != "true":
            row["price_response_1d"] = "not_calculated"
            row["price_response_10d"] = "not_calculated"
            row["price_response_20d"] = "not_calculated"
            row["benchmark_relative_10d"] = "not_calculated"
            continue
        try:
            date = pd.Timestamp(row["event_date"])
        except Exception:
            continue
        values = {1: response(xbi, date, 1), 10: response(xbi, date, 10), 20: response(xbi, date, 20)}
        row["price_response_1d"] = "not_calculated" if values[1] is None else f"{values[1]:.4f}"
        row["price_response_10d"] = "not_calculated" if values[10] is None else f"{values[10]:.4f}"
        row["price_response_20d"] = "not_calculated" if values[20] is None else f"{values[20]:.4f}"
        benchmark = response(spy, date, 10)
        row["benchmark_relative_10d"] = "not_calculated" if values[10] is None or benchmark is None else f"{values[10]-benchmark:.4f}"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def drawdowns(series: pd.Series) -> pd.DataFrame:
    running = series.cummax()
    dd = series / running - 1
    out: list[dict] = []
    active = False
    peak = trough = None
    trough_value = 0.0
    for date, value in dd.items():
        if value <= -0.10 and not active:
            active = True
            peak = series.loc[:date].idxmax()
            trough, trough_value = date, float(value)
        elif active and value < trough_value:
            trough, trough_value = date, float(value)
        elif active and value >= -0.02:
            out.append({"peak": str(peak.date()), "trough": str(trough.date()), "recovery": str(date.date()), "drawdown": trough_value})
            active = False
    if active:
        out.append({"peak": str(peak.date()), "trough": str(trough.date()), "recovery": "unrecovered", "drawdown": trough_value})
    return pd.DataFrame(out)


def svg_chart(frame: pd.DataFrame, path: Path) -> None:
    width, height = 1120, 560
    left, right, top, bottom = 72, 24, 82, 62
    plot_w, plot_h = width - left - right, height - top - bottom
    y_min, y_max = float(frame.min().min()) * 0.94, float(frame.max().max()) * 1.06
    x0, x1 = frame.index.min(), frame.index.max()

    def x(date: pd.Timestamp) -> float:
        return left + (date - x0).days / max((x1 - x0).days, 1) * plot_w

    def y(value: float) -> float:
        return top + (y_max - value) / max(y_max - y_min, 1e-9) * plot_h

    def points(series: pd.Series) -> str:
        return " ".join(f"{x(date):.1f},{y(float(value)):.1f}" for date, value in series.dropna().items())

    grid: list[str] = []
    for value in np.linspace(y_min, y_max, 6):
        ypos = y(float(value))
        grid += [f'<line x1="{left}" y1="{ypos:.1f}" x2="{width-right}" y2="{ypos:.1f}" class="grid"/>',
                 f'<text x="{left-10}" y="{ypos+4:.1f}" text-anchor="end" class="axis">{value:.0f}</text>']
    xlabels: list[str] = []
    for year in range(x0.year, x1.year + 1):
        date = pd.Timestamp(f"{year}-01-01")
        if x0 <= date <= x1:
            xlabels.append(f'<text x="{x(date):.1f}" y="{height-28}" text-anchor="middle" class="axis">{year}</text>')

    reset = pd.Timestamp("2025-04-08")
    bx, rx = x(BREAKOUT), x(reset)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="XBI versus SPY since 2024">
<style>.grid{{stroke:#dce3e7;stroke-width:1}}.axis{{fill:#687783;font:12px Arial}}.title{{fill:#17212b;font:bold 20px Arial}}.subtitle{{fill:#687783;font:12px Arial}}.phase{{fill:#4f606d;font:bold 11px Arial;letter-spacing:.6px}}.xbi{{fill:none;stroke:#7b2d8b;stroke-width:3}}.spy{{fill:none;stroke:#7b8790;stroke-width:2}}.reset{{stroke:#a83a3a;stroke-width:1.4;stroke-dasharray:5 4}}.breakout{{stroke:#237052;stroke-width:1.6;stroke-dasharray:5 4}}.reset-label{{fill:#a83a3a;font:bold 11px Arial}}.breakout-label{{fill:#237052;font:bold 11px Arial}}.legend{{fill:#17212b;font:12px Arial}}</style>
<rect x="0" y="0" width="{width}" height="{height}" fill="#fff"/><text x="{left}" y="25" class="title">XBI Biotechnology Theme vs. SPY</text><text x="{left}" y="44" class="subtitle">Adjusted close; normalized to 100 on 2 Jan. 2024; breakout rule: new 126-session high plus positive 20-session relative performance</text>
<rect x="{left}" y="{top}" width="{rx-left:.1f}" height="{plot_h}" fill="#f6f3f8"/><rect x="{rx:.1f}" y="{top}" width="{bx-rx:.1f}" height="{plot_h}" fill="#fff4ed"/><rect x="{bx:.1f}" y="{top}" width="{width-right-bx:.1f}" height="{plot_h}" fill="#eef7f2"/>
<text x="{(left+rx)/2:.1f}" y="{top-9}" text-anchor="middle" class="phase">ATTEMPTED 2024 RECOVERY</text><text x="{(rx+bx)/2:.1f}" y="{top-9}" text-anchor="middle" class="phase">POLICY / FUNDING RESET</text><text x="{(bx+width-right)/2:.1f}" y="{top-9}" text-anchor="middle" class="phase">VALIDATION</text>
{''.join(grid)}{''.join(xlabels)}<line x1="{rx:.1f}" y1="{top}" x2="{rx:.1f}" y2="{height-bottom}" class="reset"/><text x="{rx-7:.1f}" y="{top+18}" text-anchor="end" class="reset-label">8 Apr. 2025 trough [E0010]</text><line x1="{bx:.1f}" y1="{top}" x2="{bx:.1f}" y2="{height-bottom}" class="breakout"/><text x="{bx+7:.1f}" y="{top+18}" class="breakout-label">Elected breakout: 22 Aug. 2025 [E0017]</text>
<polyline points="{points(frame['XBI'])}" class="xbi"/><polyline points="{points(frame['SPY'])}" class="spy"/><line x1="{width-230}" y1="25" x2="{width-202}" y2="25" class="xbi"/><text x="{width-194}" y="29" class="legend">XBI</text><line x1="{width-130}" y1="25" x2="{width-102}" y2="25" class="spy"/><text x="{width-94}" y="29" class="legend">SPY</text></svg>'''
    path.write_text(svg, encoding="utf-8")


def main() -> None:
    RAW.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    retrieved = datetime.now(UTC).isoformat()
    frames = {symbol: download(symbol) for symbol in ("XBI", "SPY")}
    manifest = []
    for symbol, frame in frames.items():
        path = RAW / f"{symbol}.csv"
        frame.to_csv(path, index_label="Date")
        manifest.append({"symbol": symbol, "path": str(path.relative_to(ROOT)), "sha256": sha256(path),
                         "rows": len(frame), "first": str(frame.index.min().date()), "last": str(frame.index.max().date()),
                         "retrieved_at": retrieved})
    prices = pd.concat({symbol: frame["Adj Close"] for symbol, frame in frames.items()}, axis=1).dropna()
    prices.columns = [str(col) for col in prices.columns]
    prices.to_csv(PROCESSED / "xbi_spy_adjusted_prices.csv", index_label="Date")
    returns = prices.pct_change(fill_method=None)
    returns.to_csv(PROCESSED / "xbi_spy_daily_returns.csv", index_label="Date")
    theme = prices.loc[prices.index >= THEME_START]
    normalized = theme / theme.iloc[0] * 100
    normalized.to_csv(PROCESSED / "xbi_spy_normalized.csv", index_label="Date")
    dd = drawdowns(theme["XBI"])
    dd.to_csv(PROCESSED / "drawdown_candidates.csv", index=False)
    svg_chart(normalized, PROCESSED / "xbi_price_chart.svg")
    rolling_high = prices["XBI"].rolling(126).max()
    rel20 = returns["XBI"].rolling(20).apply(lambda values: np.prod(1 + values) - 1, raw=True) - returns["SPY"].rolling(20).apply(lambda values: np.prod(1 + values) - 1, raw=True)
    confirmed = bool(prices.loc[BREAKOUT, "XBI"] >= rolling_high.loc[BREAKOUT] - 1e-8 and rel20.loc[BREAKOUT] > 0)
    current_peak = theme["XBI"].idxmax()
    metrics = {
        "theme_start": str(theme.index[0].date()), "breakout_session": str(BREAKOUT.date()),
        "as_of": str(theme.index[-1].date()), "breakout_rule_confirmed": confirmed,
        "xbi_return_since_2024": float(theme["XBI"].iloc[-1] / theme["XBI"].iloc[0] - 1),
        "spy_return_since_2024": float(theme["SPY"].iloc[-1] / theme["SPY"].iloc[0] - 1),
        "relative_since_2024": float(theme["XBI"].iloc[-1] / theme["XBI"].iloc[0] - theme["SPY"].iloc[-1] / theme["SPY"].iloc[0]),
        "xbi_return_since_breakout": float(prices.loc[:theme.index[-1], "XBI"].iloc[-1] / prices.loc[BREAKOUT, "XBI"] - 1),
        "spy_return_since_breakout": float(prices.loc[:theme.index[-1], "SPY"].iloc[-1] / prices.loc[BREAKOUT, "SPY"] - 1),
        "current_peak": str(current_peak.date()),
        "drawdown_from_current_peak": float(theme["XBI"].iloc[-1] / theme.loc[current_peak, "XBI"] - 1),
        "maximum_drawdown_since_2024": float((theme["XBI"] / theme["XBI"].cummax() - 1).min()),
    }
    (PROCESSED / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    (RAW / "download_manifest.json").write_text(json.dumps({"retrieved_at": retrieved, "requested_start": START,
        "requested_end_exclusive": END, "files": manifest, "method": "Yahoo Finance adjusted close via yfinance",
        "limitations": ["XBI is an equal-weighted ETF proxy, not the biotech industry itself.", "Daily closes do not capture intraday event timing."]}, indent=2) + "\n", encoding="utf-8")
    update_event_returns(prices["XBI"], prices["SPY"])
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
