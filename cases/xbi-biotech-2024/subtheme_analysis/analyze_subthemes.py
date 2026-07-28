#!/usr/bin/env python3
"""Build constituent performance inputs for the XBI expression analysis."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
PROCESSED = ROOT / "processed"
HOLDINGS_FILE = RAW / "xbi_holdings_2026-07-23.xlsx"
START = pd.Timestamp("2024-01-02")
BREAKOUT = pd.Timestamp("2025-08-22")
END_EXCLUSIVE = "2026-07-26"
BENCHMARKS = ["XBI", "SPY"]

# Companies acquired or under definitive agreements during the selected cycle can
# disappear from a current-holdings screen. Keep them in a separate exit cohort.
ACQUISITION_EXITS = {
    "BPMC": {"name": "Blueprint Medicines", "deal": "Sanofi", "announcement": "2025-06-02"},
    "VRNA": {"name": "Verona Pharma", "deal": "Merck", "announcement": "2025-07-09"},
    "ETNB": {"name": "89bio", "deal": "Roche", "announcement": "2025-09-18"},
    "AKRO": {"name": "Akero Therapeutics", "deal": "Novo Nordisk", "announcement": "2025-10-09"},
    "NUVL": {"name": "Nuvalent", "deal": "GSK", "announcement": "2026-06-09"},
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_holdings() -> pd.DataFrame:
    frame = pd.read_excel(HOLDINGS_FILE, sheet_name="holdings", header=4)
    frame["Weight"] = pd.to_numeric(frame["Weight"], errors="coerce")
    frame = frame[frame["Ticker"].notna() & frame["Weight"].notna()].copy()
    frame["Ticker"] = frame["Ticker"].astype(str).str.strip().str.upper()
    frame = frame[frame["Ticker"].map(lambda value: bool(re.fullmatch(r"[A-Z]{1,5}", value)))]
    frame = frame[~frame["Name"].astype(str).str.contains("CONTRA|MONEY MARKET|US DOLLAR|EARNOUT", case=False, regex=True)]
    return frame[["Ticker", "Name", "Weight", "Shares Held"]].drop_duplicates("Ticker")


def download_prices(tickers: list[str]) -> pd.DataFrame:
    data = yf.download(tickers, start="2024-01-01", end=END_EXCLUSIVE, auto_adjust=False,
                       actions=False, progress=False, group_by="column", threads=True)
    if isinstance(data.columns, pd.MultiIndex):
        adjusted = data["Adj Close"].copy()
    else:
        adjusted = data[["Adj Close"]].copy()
        adjusted.columns = tickers[:1]
    adjusted.index = pd.to_datetime(adjusted.index).tz_localize(None)
    return adjusted.sort_index()


def first_on_or_after(series: pd.Series, date: pd.Timestamp) -> tuple[pd.Timestamp, float] | None:
    eligible = series.loc[series.index >= date].dropna()
    if eligible.empty:
        return None
    return eligible.index[0], float(eligible.iloc[0])


def last_value(series: pd.Series, end: pd.Timestamp | None = None) -> tuple[pd.Timestamp, float] | None:
    eligible = series.dropna() if end is None else series.loc[series.index <= end].dropna()
    if eligible.empty:
        return None
    return eligible.index[-1], float(eligible.iloc[-1])


def total_return(series: pd.Series, start: pd.Timestamp, end: pd.Timestamp | None = None) -> float | None:
    first = first_on_or_after(series, start)
    last = last_value(series, end)
    if first is None or last is None or last[0] <= first[0]:
        return None
    return last[1] / first[1] - 1


def max_drawdown(series: pd.Series, start: pd.Timestamp) -> float | None:
    values = series.loc[series.index >= start].dropna()
    if len(values) < 2:
        return None
    return float((values / values.cummax() - 1).min())


def annual_return(series: pd.Series, year: int) -> float | None:
    values = series.loc[(series.index.year == year)].dropna()
    if len(values) < 2:
        return None
    return float(values.iloc[-1] / values.iloc[0] - 1)


def metrics_for(ticker: str, series: pd.Series, name: str, cohort: str, weight: float | None,
                xbi: pd.Series) -> dict:
    history = series.dropna()
    first_date = history.index[0] if not history.empty else pd.NaT
    last_date = history.index[-1] if not history.empty else pd.NaT
    full_comparable = bool(not history.empty and first_date <= START)
    breakout_comparable = bool(not history.empty and first_date <= BREAKOUT)
    full_return = total_return(series, START) if full_comparable else None
    breakout_return = total_return(series, BREAKOUT) if breakout_comparable else None
    since_listing_return = None
    if not history.empty and len(history) > 1:
        since_listing_return = float(history.iloc[-1] / history.iloc[0] - 1)
    daily = history.pct_change(fill_method=None).dropna()
    xbi_full = total_return(xbi, START)
    xbi_breakout = total_return(xbi, BREAKOUT)
    calendar = {year: annual_return(series, year) for year in (2024, 2025, 2026)}
    positive_years = sum(value is not None and value > 0 for value in calendar.values())
    return {
        "ticker": ticker,
        "name": name,
        "cohort": cohort,
        "current_weight_pct": weight,
        "first_price_date": "" if pd.isna(first_date) else str(first_date.date()),
        "last_price_date": "" if pd.isna(last_date) else str(last_date.date()),
        "full_cycle_comparable": full_comparable,
        "post_breakout_comparable": breakout_comparable,
        "return_since_2024": full_return,
        "relative_to_xbi_since_2024": None if full_return is None or xbi_full is None else full_return - xbi_full,
        "return_since_breakout": breakout_return,
        "relative_to_xbi_since_breakout": None if breakout_return is None or xbi_breakout is None else breakout_return - xbi_breakout,
        "return_since_first_available": since_listing_return,
        "return_2024": calendar[2024],
        "return_2025": calendar[2025],
        "return_2026_ytd": calendar[2026],
        "positive_calendar_periods": positive_years,
        "max_drawdown_since_2024_or_listing": max_drawdown(series, START if full_comparable else first_date),
        "annualized_volatility": None if len(daily) < 20 else float(daily.std() * np.sqrt(252)),
        "largest_up_day": None if daily.empty else float(daily.max()),
        "largest_down_day": None if daily.empty else float(daily.min()),
        "observations": int(history.shape[0]),
    }


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    holdings = load_holdings()
    tickers = sorted(set(holdings["Ticker"]) | set(ACQUISITION_EXITS) | set(BENCHMARKS))
    prices = download_prices(tickers)
    prices.to_csv(PROCESSED / "constituent_adjusted_prices.csv", index_label="Date")
    rows = []
    holding_map = holdings.set_index("Ticker").to_dict("index")
    for ticker in tickers:
        if ticker in BENCHMARKS or ticker not in prices.columns:
            continue
        if ticker in holding_map:
            meta = holding_map[ticker]
            name, cohort, weight = str(meta["Name"]).title(), "current_xbi_holding", float(meta["Weight"])
        else:
            meta = ACQUISITION_EXITS[ticker]
            name, cohort, weight = meta["name"], "acquisition_exit", None
        rows.append(metrics_for(ticker, prices[ticker], name, cohort, weight, prices["XBI"]))
    result = pd.DataFrame(rows)
    result.to_csv(PROCESSED / "stock_performance.csv", index=False)
    holdings.to_csv(PROCESSED / "current_xbi_holdings.csv", index=False)
    failures = [ticker for ticker in tickers if ticker not in prices.columns or prices[ticker].dropna().empty]
    manifest = {
        "generated_at": datetime.now(UTC).isoformat(),
        "holdings_as_of": "2026-07-23",
        "price_last_available": str(prices.dropna(how="all").index[-1].date()),
        "holdings_source": "https://www.ssga.com/library-content/products/fund-data/etfs/us/holdings-daily-us-en-xbi.xlsx",
        "holdings_sha256": sha256(HOLDINGS_FILE),
        "price_provider": "Yahoo Finance via yfinance",
        "start": str(START.date()),
        "breakout": str(BREAKOUT.date()),
        "end_exclusive": END_EXCLUSIVE,
        "equity_holdings_after_filter": int(len(holdings)),
        "acquisition_exit_tickers": ACQUISITION_EXITS,
        "price_failures": failures,
        "methodology": [
            "Adjusted-close total returns use the first eligible session on or after each fixed start date.",
            "Companies not trading by the fixed start are excluded from that comparable cohort and ranked separately from first available price.",
            "Current holdings create survivorship bias; selected acquisition exits are shown separately and are not treated as a complete historical-membership reconstruction.",
            "Current ETF weights are descriptive only and are not used to reconstruct historical contribution.",
        ],
    }
    (PROCESSED / "data_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(result), "holdings": len(holdings), "failures": failures,
                      "last_price": manifest["price_last_available"]}, indent=2))


if __name__ == "__main__":
    main()
