#!/usr/bin/env python3
"""Build fixed-cohort stock and subsector returns for the post-2020 oil & gas cycle."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
PROCESSED = ROOT / "processed"
BREAKOUT = pd.Timestamp("2020-11-09")
SECONDARY = pd.Timestamp("2022-02-24")
END_EXCLUSIVE = "2026-07-26"
BENCHMARKS = ["XLE", "SPY", "XOP", "OIH", "AMLP", "CRAK", "FCG", "USO", "BNO", "UNG"]


MANUAL = {
    # Globally diversified producers and majors with liquid U.S. listings.
    "BP": ("BP", "Integrated majors"), "SHEL": ("Shell", "Integrated majors"),
    "TTE": ("TotalEnergies", "Integrated majors"), "EQNR": ("Equinor", "Integrated majors"),
    "E": ("Eni", "Integrated majors"), "PBR": ("Petrobras", "Integrated majors"),
    "YPF": ("YPF", "Integrated majors"), "CNQ": ("Canadian Natural Resources", "Canadian producers"),
    "SU": ("Suncor", "Canadian producers"), "VRN": ("Veren", "Canadian producers"),
    # Midstream and LNG are underrepresented in XLE/XOP.
    "EPD": ("Enterprise Products Partners", "Midstream / LNG"),
    "ET": ("Energy Transfer", "Midstream / LNG"), "MPLX": ("MPLX", "Midstream / LNG"),
    "PAA": ("Plains All American", "Midstream / LNG"), "PAGP": ("Plains GP", "Midstream / LNG"),
    "LNG": ("Cheniere Energy", "Midstream / LNG"), "CQP": ("Cheniere Energy Partners", "Midstream / LNG"),
    "ENB": ("Enbridge", "Midstream / LNG"), "TRP": ("TC Energy", "Midstream / LNG"),
    # Services and equipment are underrepresented in XLE/XOP.
    "FTI": ("TechnipFMC", "Oilfield services / equipment"), "NOV": ("NOV", "Oilfield services / equipment"),
    "CHX": ("ChampionX", "Oilfield services / equipment"), "LBRT": ("Liberty Energy", "Oilfield services / equipment"),
    "RIG": ("Transocean", "Oilfield services / equipment"), "VAL": ("Valaris", "Oilfield services / equipment"),
    "NE": ("Noble", "Oilfield services / equipment"), "HP": ("Helmerich & Payne", "Oilfield services / equipment"),
    "NBR": ("Nabors", "Oilfield services / equipment"), "TDW": ("Tidewater", "Oilfield services / equipment"),
    "CTRA": ("Coterra Energy", "Gas-weighted E&P"),
}


SUBSECTOR = {
    "XOM": "Integrated majors", "CVX": "Integrated majors",
    "COP": "Diversified E&P", "EOG": "Diversified E&P", "OXY": "Diversified E&P",
    "FANG": "Oil-weighted E&P", "DVN": "Diversified E&P", "APA": "Diversified E&P",
    "OVV": "Diversified E&P", "SM": "Oil-weighted E&P", "PR": "Oil-weighted E&P",
    "CHRD": "Oil-weighted E&P", "MUR": "Oil-weighted E&P", "MTDR": "Oil-weighted E&P",
    "MGY": "Oil-weighted E&P", "CRC": "Oil-weighted E&P", "NOG": "Oil-weighted E&P",
    "TALO": "Oil-weighted E&P", "KOS": "Oil-weighted E&P", "EGY": "Oil-weighted E&P",
    "VTS": "Oil-weighted E&P", "SOC": "Oil-weighted E&P",
    "EQT": "Gas-weighted E&P", "EXE": "Gas-weighted E&P", "CNX": "Gas-weighted E&P",
    "RRC": "Gas-weighted E&P", "AR": "Gas-weighted E&P", "GPOR": "Gas-weighted E&P",
    "CRK": "Gas-weighted E&P", "BKV": "Gas-weighted E&P", "DEC": "Gas-weighted E&P",
    "MPC": "Refiners", "VLO": "Refiners", "PSX": "Refiners", "PBF": "Refiners",
    "PARR": "Refiners", "DK": "Refiners", "DINO": "Refiners", "CLMT": "Refiners", "CVI": "Refiners",
    "WMB": "Midstream / LNG", "KMI": "Midstream / LNG", "TRGP": "Midstream / LNG", "OKE": "Midstream / LNG",
    "VG": "Midstream / LNG",
    "SLB": "Oilfield services / equipment", "BKR": "Oilfield services / equipment", "HAL": "Oilfield services / equipment",
    "TPL": "Minerals / royalties", "VNOM": "Minerals / royalties",
}


IDENTITY_START = {
    "CHRD": "2022-07-05", "PR": "2022-09-12", "VTS": "2023-01-17",
    "DEC": "2023-12-20", "SOC": "2024-02-15", "BKV": "2024-09-26",
    "EXE": "2024-10-02", "VG": "2025-01-24", "VAL": "2021-05-03", "NE": "2021-06-09",
}


EXCLUDE = {
    "WKC": "Fuel distribution/trading is not a direct upstream, refining, service, or infrastructure expression.",
    "GPRE": "Biofuels is treated as an adjacent cycle.", "REX": "Biofuels is treated as an adjacent cycle.",
    "GEVO": "Low-carbon fuels is treated as an adjacent cycle.", "CLNE": "Alternative fuels is treated as an adjacent cycle.",
    "NUAI": "Digital/power transition does not have a continuous oil-and-gas operating history.",
}


def load_ssga(path: Path, source: str) -> pd.DataFrame:
    frame = pd.read_excel(path, sheet_name="holdings", header=4)
    frame["Weight"] = pd.to_numeric(frame["Weight"], errors="coerce")
    frame = frame[frame["Ticker"].notna() & frame["Weight"].notna()].copy()
    frame["Ticker"] = frame["Ticker"].astype(str).str.strip().str.upper()
    frame = frame[frame["Ticker"].map(lambda x: bool(re.fullmatch(r"[A-Z.-]{1,8}", x)))]
    frame = frame[~frame["Name"].astype(str).str.contains("CASH|CONTRA|EARNOUT|MONEY MARKET|US DOLLAR", case=False, regex=True)]
    frame["source_universe"] = source
    return frame[["Ticker", "Name", "Weight", "source_universe"]]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def universe() -> pd.DataFrame:
    holdings = pd.concat([
        load_ssga(RAW / "xle_holdings.xlsx", "XLE"),
        load_ssga(RAW / "xop_holdings.xlsx", "XOP"),
    ], ignore_index=True)
    records = {}
    for row in holdings.itertuples(index=False):
        rec = records.setdefault(row.Ticker, {"ticker": row.Ticker, "name": str(row.Name).title(), "sources": [], "weights": []})
        rec["sources"].append(row.source_universe)
        rec["weights"].append(float(row.Weight))
    for ticker, (name, group) in MANUAL.items():
        rec = records.setdefault(ticker, {"ticker": ticker, "name": name, "sources": [], "weights": []})
        rec["sources"].append("manual_global_or_gap_fill")
        SUBSECTOR[ticker] = group
    rows = []
    for ticker, rec in records.items():
        rows.append({
            "ticker": ticker, "name": rec["name"], "source_universe": "|".join(sorted(set(rec["sources"]))),
            "current_source_weight_pct": max(rec["weights"]) if rec["weights"] else np.nan,
            "subsector": SUBSECTOR.get(ticker, "Other / adjacent"),
            "include": ticker not in EXCLUDE and ticker in SUBSECTOR,
            "exclusion_note": EXCLUDE.get(ticker, ""),
            "identity_start_override": IDENTITY_START.get(ticker, ""),
        })
    return pd.DataFrame(rows).sort_values("ticker")


def first(series: pd.Series, date: pd.Timestamp) -> tuple[pd.Timestamp, float] | None:
    values = series.loc[series.index >= date].dropna()
    return None if values.empty else (values.index[0], float(values.iloc[0]))


def ret(series: pd.Series, start: pd.Timestamp) -> float | None:
    f = first(series, start)
    values = series.dropna()
    if f is None or len(values) < 2 or values.index[-1] <= f[0]:
        return None
    return float(values.iloc[-1] / f[1] - 1)


def max_dd(series: pd.Series, start: pd.Timestamp) -> float | None:
    values = series.loc[series.index >= start].dropna()
    return None if len(values) < 2 else float((values / values.cummax() - 1).min())


def annual(series: pd.Series, year: int) -> float | None:
    values = series[series.index.year == year].dropna()
    return None if len(values) < 2 else float(values.iloc[-1] / values.iloc[0] - 1)


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    uni = universe()
    tickers = sorted(set(uni.ticker) | set(BENCHMARKS))
    raw = yf.download(tickers, start="2020-01-01", end=END_EXCLUSIVE, auto_adjust=False,
                      actions=False, progress=False, threads=True)
    prices = raw["Adj Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Adj Close"]]
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    prices.to_csv(PROCESSED / "adjusted_prices.csv", index_label="Date")

    bench = {ticker: ret(prices[ticker], BREAKOUT) for ticker in ["XLE", "SPY"]}
    rows = []
    for row in uni.itertuples(index=False):
        series = prices[row.ticker] if row.ticker in prices.columns else pd.Series(dtype=float)
        history = series.dropna()
        if history.empty:
            first_date = pd.NaT
            identity_start = pd.NaT
        else:
            first_date = history.index[0]
            identity_start = pd.Timestamp(row.identity_start_override) if row.identity_start_override else first_date
        comparable = bool(pd.notna(identity_start) and identity_start <= BREAKOUT)
        r_full = ret(series, BREAKOUT) if comparable else None
        r_secondary = ret(series, SECONDARY) if pd.notna(identity_start) and identity_start <= SECONDARY else None
        r_identity = ret(series, identity_start) if pd.notna(identity_start) else None
        daily = history.pct_change(fill_method=None).dropna()
        calendar = {year: annual(series, year) for year in range(2021, 2027)}
        rows.append({
            **row._asdict(), "first_price_date": "" if pd.isna(first_date) else str(first_date.date()),
            "identity_start": "" if pd.isna(identity_start) else str(identity_start.date()),
            "full_cycle_comparable": comparable, "return_since_breakout": r_full,
            "relative_to_xle": None if r_full is None else r_full - bench["XLE"],
            "relative_to_spy": None if r_full is None else r_full - bench["SPY"],
            "return_since_russia_invasion": r_secondary, "return_since_identity_start": r_identity,
            **{f"return_{year}": calendar[year] for year in calendar},
            "positive_calendar_periods": sum(v is not None and v > 0 for v in calendar.values()),
            "max_drawdown": max_dd(series, BREAKOUT if comparable else identity_start) if pd.notna(identity_start) else None,
            "max_drawdown_since_russia_invasion": max_dd(series, SECONDARY) if r_secondary is not None else None,
            "annualized_volatility": None if len(daily) < 20 else float(daily.std() * np.sqrt(252)),
            "largest_up_day": None if daily.empty else float(daily.max()),
            "largest_down_day": None if daily.empty else float(daily.min()),
            "observations": int(len(history)),
        })
    metrics = pd.DataFrame(rows)
    metrics.to_csv(PROCESSED / "stock_performance.csv", index=False)
    uni.to_csv(PROCESSED / "stock_universe.csv", index=False)

    fixed = metrics[(metrics.include == True) & (metrics.full_cycle_comparable == True) & metrics.return_since_breakout.notna()]
    group_rows = []
    for group, part in fixed.groupby("subsector"):
        values = part.return_since_breakout
        group_rows.append({
            "subsector": group, "n": len(part), "median_return": values.median(), "mean_return": values.mean(),
            "positive_rate": (values > 0).mean(), "beat_xle_rate": (values > bench["XLE"]).mean(),
            "beat_spy_rate": (values > bench["SPY"]).mean(), "median_max_drawdown": part.max_drawdown.median(),
            "median_positive_periods": part.positive_calendar_periods.median(), "return_dispersion": values.std(ddof=0),
            "robust_sample": len(part) >= 5,
        })
    groups = pd.DataFrame(group_rows).sort_values(["robust_sample", "median_return"], ascending=[False, False])
    groups.to_csv(PROCESSED / "subsector_performance.csv", index=False)

    xle_secondary = ret(prices["XLE"], SECONDARY)
    spy_secondary = ret(prices["SPY"], SECONDARY)
    window_rows = []
    for window, return_col, dd_col, xle_return, spy_return in [
        ("post_vaccine_breakout", "return_since_breakout", "max_drawdown", bench["XLE"], bench["SPY"]),
        ("post_russia_invasion", "return_since_russia_invasion", "max_drawdown_since_russia_invasion", xle_secondary, spy_secondary),
    ]:
        cohort = metrics[(metrics.include == True) & metrics[return_col].notna()]
        for group, part in cohort.groupby("subsector"):
            values = part[return_col]
            window_rows.append({
                "window": window, "subsector": group, "n": len(part),
                "median_return": values.median(), "mean_return": values.mean(),
                "positive_rate": (values > 0).mean(), "beat_xle_rate": (values > xle_return).mean(),
                "beat_spy_rate": (values > spy_return).mean(), "median_max_drawdown": part[dd_col].median(),
                "robust_sample": len(part) >= 5,
            })
    pd.DataFrame(window_rows).sort_values(["window", "robust_sample", "median_return"], ascending=[True, False, False]).to_csv(
        PROCESSED / "subsector_window_performance.csv", index=False)
    fixed.sort_values("return_since_breakout", ascending=False).to_csv(PROCESSED / "stock_rankings.csv", index=False)
    metrics[(metrics.include == True) & (metrics.full_cycle_comparable == False)].sort_values(
        "return_since_identity_start", ascending=False).to_csv(PROCESSED / "new_identity_rankings.csv", index=False)

    etf_rows = []
    for ticker in BENCHMARKS:
        if ticker not in prices:
            continue
        series = prices[ticker]
        etf_rows.append({"ticker": ticker, "return_since_breakout": ret(series, BREAKOUT),
                         "return_since_russia_invasion": ret(series, SECONDARY),
                         "max_drawdown": max_dd(series, BREAKOUT)})
    pd.DataFrame(etf_rows).to_csv(PROCESSED / "etf_benchmark_performance.csv", index=False)

    manifest = {
        "generated_at": datetime.now(UTC).isoformat(), "breakout": str(BREAKOUT.date()),
        "secondary_window": str(SECONDARY.date()), "price_last_available": str(prices.dropna(how="all").index[-1].date()),
        "price_provider": "Yahoo Finance via yfinance", "return_field": "adjusted close total-return proxy",
        "official_holdings": {
            "XLE": {"path": "raw/xle_holdings.xlsx", "sha256": sha256(RAW / "xle_holdings.xlsx")},
            "XOP": {"path": "raw/xop_holdings.xlsx", "sha256": sha256(RAW / "xop_holdings.xlsx")},
        },
        "universe_count": int(len(uni)), "included_count": int(uni.include.sum()),
        "fixed_cohort_count": int(len(fixed)), "price_failures": sorted([t for t in tickers if t not in prices or prices[t].dropna().empty]),
        "benchmark_returns": bench,
        "limitations": [
            "Current XLE/XOP holdings create survivorship and reconstitution bias; manual additions improve subsection coverage but do not reconstruct every historical constituent.",
            "Adjusted prices approximate distributions but do not capture investor-specific MLP taxation.",
            "Primary subsector labels simplify diversified business mixes and can change through mergers and asset sales.",
            "Companies whose current identity began after the breakout are ranked separately.",
        ],
    }
    (PROCESSED / "stock_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
