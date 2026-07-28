#!/usr/bin/env python3
"""Build the IXC-centered 2025-current global energy cross-section."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
P = ROOT / "processed"
START = pd.Timestamp("2025-01-02")
CUTOFF = pd.Timestamp("2026-07-24")
BREAKOUT = pd.Timestamp("2026-01-02")


YF_MAP = {
    "SHEL": "SHEL.L", "TTE": "TTE.PA", "ENB": "ENB.TO", "BP.": "BP.L", "CNQ": "CNQ.TO",
    "SU": "SU.TO", "TRP": "TRP.TO", "ENI": "ENI.MI", "WDS": "WDS.AX", "CVE": "CVE.TO",
    "CCO": "CCO.TO", "PBRA": "PBR-A", "EQNR": "EQNR.OL", "REP": "REP.MC", "PPL": "PPL.TO",
    "857": "0857.HK", "5020": "5020.T", "1605": "1605.T", "IMO": "IMO.TO", "STO": "STO.AX",
    "TOU": "TOU.TO", "NESTE": "NESTE.HE", "AKRBP": "AKRBP.OL", "OMV": "OMV.VI", "GALP": "GALP.LS",
    "TEN": "TEN.MI", "DCC": "DCC.L",
}


FX = {
    "USD": (None, 1.0), "GBP": ("GBPUSD=X", 0.01), "EUR": ("EURUSD=X", 1.0),
    "CAD": ("CADUSD=X", 1.0), "AUD": ("AUDUSD=X", 1.0), "NOK": ("NOKUSD=X", 1.0),
    "HKD": ("HKDUSD=X", 1.0), "JPY": ("JPYUSD=X", 1.0),
}


SATELLITES = [
    ("LNG", "Cheniere Energy", "United States", "USD"), ("CQP", "Cheniere Energy Partners", "United States", "USD"),
    ("GLNG", "Golar LNG", "Bermuda", "USD"), ("FLNG", "FLEX LNG", "Bermuda", "USD"),
    ("AR", "Antero Resources", "United States", "USD"), ("RRC", "Range Resources", "United States", "USD"),
    ("CNX", "CNX Resources", "United States", "USD"), ("PR", "Permian Resources", "United States", "USD"),
    ("CHRD", "Chord Energy", "United States", "USD"), ("NOG", "Northern Oil and Gas", "United States", "USD"),
    ("PBF", "PBF Energy", "United States", "USD"), ("DINO", "HF Sinclair", "United States", "USD"),
    ("VAL", "Valaris", "Bermuda", "USD"), ("NE", "Noble Corporation", "United Kingdom", "USD"),
    ("RIG", "Transocean", "Switzerland", "USD"), ("TDW", "Tidewater", "United States", "USD"),
    ("FTI", "TechnipFMC", "United Kingdom", "USD"), ("NOV", "NOV", "United States", "USD"),
    ("HP", "Helmerich & Payne", "United States", "USD"), ("NBR", "Nabors Industries", "Bermuda", "USD"),
    ("KOS", "Kosmos Energy", "United States", "USD"), ("MUR", "Murphy Oil", "United States", "USD"),
    ("VIST", "Vista Energy", "Mexico/Argentina", "USD"), ("YPF", "YPF", "Argentina", "USD"),
]


TAX = {
    # IXC integrated and national champions.
    "XOM": ("Diversified oil & gas", "Integrated", "U.S. integrated / shale-linked", "Mixed", "United States", "Oil, gas, refining and chemicals"),
    "CVX": ("Diversified oil & gas", "Integrated", "U.S. integrated / shale-linked", "Mixed", "United States", "Oil, gas, LNG and refining"),
    "SHEL": ("Diversified oil & gas", "Integrated", "Global integrated / LNG-heavy", "Low", "Europe", "Oil, LNG, trading and refining"),
    "TTE": ("Diversified oil & gas", "Integrated", "Global integrated / LNG-heavy", "Low", "Europe", "Oil, LNG, power and refining"),
    "BP.": ("Diversified oil & gas", "Integrated", "Global integrated", "Low", "Europe", "Oil, gas and refining"),
    "ENI": ("Diversified oil & gas", "Integrated", "Global integrated / conventional", "Low", "Europe", "Oil, gas/LNG and refining"),
    "EQNR": ("Diversified oil & gas", "Integrated", "European offshore / gas-heavy", "Low", "Europe", "North Sea oil and European gas"),
    "REP": ("Diversified oil & gas", "Integrated", "Global integrated", "Low", "Europe", "Oil, gas and refining"),
    "5020": ("Refining & products", "Integrated", "Japan downstream-heavy", "Low", "Asia-Pacific", "Refining margins and domestic products"),
    "OMV": ("Diversified oil & gas", "Integrated", "European integrated", "Low", "Europe", "Oil, gas and chemicals"),
    "GALP": ("Oil-linked", "Integrated", "Atlantic conventional / refining", "Low", "Europe", "Oil discoveries, production and refining"),
    "PBR": ("Oil-linked", "Integrated", "NOC / deepwater", "Low", "Emerging markets", "Brazil pre-salt oil and policy"),
    "PBRA": ("Oil-linked", "Integrated", "NOC / deepwater", "Low", "Emerging markets", "Brazil pre-salt oil and policy"),
    "857": ("Diversified oil & gas", "Integrated", "NOC / onshore conventional", "Low", "Emerging markets", "China oil/gas production and policy"),
    "EC": ("Oil-linked", "Integrated", "NOC / conventional", "Low", "Emerging markets", "Colombia oil and policy"),
    # Producers.
    "COP": ("Oil-linked", "E&P", "U.S. shale plus global conventional", "High", "United States", "Oil prices, shale productivity and LNG"),
    "CNQ": ("Oil-linked", "E&P", "Canadian oil sands / heavy oil", "Low", "Canada", "Heavy oil differentials and long-life assets"),
    "SU": ("Oil-linked", "Integrated", "Canadian oil sands / refining", "Low", "Canada", "Oil sands utilization and refining"),
    "EOG": ("Oil-linked", "E&P", "U.S. shale", "High", "United States", "Shale oil productivity and capital discipline"),
    "DVN": ("Oil-linked", "E&P", "U.S. shale", "High", "United States", "Shale oil and variable cash returns"),
    "WDS": ("Gas & LNG-linked", "E&P / LNG", "Offshore conventional / LNG", "Low", "Asia-Pacific", "Asian LNG and offshore project execution"),
    "OXY": ("Oil-linked", "E&P", "U.S. shale plus chemicals", "High", "United States", "Permian oil and deleveraging"),
    "CVE": ("Oil-linked", "Integrated", "Canadian oil sands / refining", "Low", "Canada", "Heavy oil, utilization and refining"),
    "FANG": ("Oil-linked", "E&P", "U.S. shale", "High", "United States", "Permian productivity and returns"),
    "EQT": ("Gas & LNG-linked", "E&P", "U.S. shale gas", "High", "United States", "Henry Hub, LNG feedgas and basis"),
    "EXE": ("Gas & LNG-linked", "E&P", "U.S. shale gas", "High", "United States", "Henry Hub, LNG feedgas and basis"),
    "1605": ("Oil & LNG-linked", "E&P", "Offshore conventional / LNG", "Low", "Asia-Pacific", "Oil, Ichthys LNG and project execution"),
    "STO": ("Gas & LNG-linked", "E&P / LNG", "Offshore conventional / LNG", "Low", "Asia-Pacific", "Asian LNG and upstream projects"),
    "TOU": ("Gas & LNG-linked", "E&P", "Canadian gas / liquids", "High", "Canada", "AECO gas, liquids and LNG linkage"),
    "APA": ("Oil-linked", "E&P", "U.S. shale plus global conventional", "High", "United States", "Oil, Permian and international exploration"),
    "AKRBP": ("Oil-linked", "E&P", "North Sea offshore", "Low", "Europe", "North Sea oil and project delivery"),
    "IMO": ("Oil-linked", "Integrated", "Canadian oil sands / refining", "Low", "Canada", "Oil sands and refining"),
    # Downstream and infrastructure.
    "MPC": ("Refining & products", "Refining", "U.S. downstream", "Not applicable", "United States", "Crack spreads, utilization and buybacks"),
    "VLO": ("Refining & products", "Refining", "U.S. downstream", "Not applicable", "United States", "Crack spreads and utilization"),
    "PSX": ("Refining & products", "Refining / midstream", "U.S. downstream", "Not applicable", "United States", "Crack spreads, chemicals and midstream"),
    "ENB": ("Gas & LNG-linked", "Midstream", "North American infrastructure", "Shale-linked", "Canada", "Volumes, regulated returns and LNG connections"),
    "WMB": ("Gas & LNG-linked", "Midstream", "U.S. gas infrastructure", "Shale-linked", "United States", "Gas volumes, power and LNG feedgas"),
    "TRP": ("Gas & LNG-linked", "Midstream", "North American infrastructure", "Shale-linked", "Canada", "Gas pipelines and project execution"),
    "KMI": ("Gas & LNG-linked", "Midstream", "U.S. gas infrastructure", "Shale-linked", "United States", "Gas volumes, power and LNG feedgas"),
    "TRGP": ("Gas & NGL-linked", "Midstream", "U.S. shale infrastructure", "Shale-linked", "United States", "Permian gas/NGL volumes and fractionation"),
    "OKE": ("Gas & NGL-linked", "Midstream", "U.S. shale infrastructure", "Shale-linked", "United States", "NGL/gas volumes and integration"),
    "PPL": ("Gas & NGL-linked", "Midstream", "Canadian infrastructure", "Shale-linked", "Canada", "Volumes, fractionation and LNG connections"),
    # Services, royalties, and adjacent.
    "SLB": ("Upstream capex-linked", "Oilfield services", "Global / offshore services", "Mixed", "Global services", "International and offshore capex"),
    "BKR": ("Upstream capex & LNG-linked", "Oilfield services", "Equipment / LNG technology", "Mixed", "Global services", "LNG equipment and upstream capex"),
    "HAL": ("Upstream capex-linked", "Oilfield services", "U.S. shale services", "High", "Global services", "North American completions and international capex"),
    "TEN": ("Upstream capex-linked", "Oilfield equipment", "Pipe / global projects", "Low", "Global services", "Offshore/onshore project sanctioning"),
    "TPL": ("Oil-linked", "Minerals / royalties", "Permian royalty / water", "High", "United States", "Permian volumes and royalty economics"),
    "CCO": ("Adjacent / uranium", "Uranium", "Nuclear fuel", "Not applicable", "Canada", "Uranium and nuclear contracting"),
    "NESTE": ("Adjacent / renewable fuels", "Renewable refining", "European renewable fuels", "Not applicable", "Europe", "Renewable diesel margins and policy"),
    "DCC": ("Distribution", "Distribution", "European energy distribution", "Not applicable", "Europe", "Distribution margins and portfolio actions"),
    # Satellite expressions.
    "LNG": ("Gas & LNG-linked", "LNG exporter", "U.S. LNG infrastructure", "Shale-linked", "United States", "Contracted LNG volumes and spreads"),
    "CQP": ("Gas & LNG-linked", "LNG exporter", "U.S. LNG infrastructure", "Shale-linked", "United States", "Contracted LNG volumes and distributions"),
    "GLNG": ("Gas & LNG-linked", "LNG infrastructure", "Floating LNG", "Low", "Global LNG", "FLNG utilization and contracting"),
    "FLNG": ("Gas & LNG-linked", "LNG shipping", "LNG shipping", "Low", "Global LNG", "LNG shipping rates and distributions"),
    "AR": ("Gas & NGL-linked", "E&P", "U.S. shale gas / NGL", "High", "United States", "Henry Hub, NGLs and LNG feedgas"),
    "RRC": ("Gas & LNG-linked", "E&P", "U.S. shale gas", "High", "United States", "Henry Hub and LNG feedgas"),
    "CNX": ("Gas & LNG-linked", "E&P", "U.S. shale gas", "High", "United States", "Appalachian gas and basis"),
    "PR": ("Oil-linked", "E&P", "U.S. shale", "High", "United States", "Permian oil productivity"),
    "CHRD": ("Oil-linked", "E&P", "U.S. shale", "High", "United States", "Williston oil productivity"),
    "NOG": ("Oil-linked", "E&P", "U.S. shale non-operated", "High", "United States", "Shale acquisitions and operator activity"),
    "PBF": ("Refining & products", "Refining", "U.S. downstream", "Not applicable", "United States", "Crack spreads and utilization"),
    "DINO": ("Refining & products", "Refining", "U.S. downstream", "Not applicable", "United States", "Midcontinent/West cracks and utilization"),
    "VAL": ("Upstream capex-linked", "Offshore driller", "Offshore drilling", "Low", "Global services", "Deepwater dayrates and backlog"),
    "NE": ("Upstream capex-linked", "Offshore driller", "Offshore drilling", "Low", "Global services", "Deepwater dayrates and backlog"),
    "RIG": ("Upstream capex-linked", "Offshore driller", "Offshore drilling", "Low", "Global services", "Deepwater dayrates, utilization and debt"),
    "TDW": ("Upstream capex-linked", "Offshore marine", "Offshore vessel supply", "Low", "Global services", "Offshore vessel dayrates and utilization"),
    "FTI": ("Upstream capex-linked", "Subsea equipment", "Subsea / offshore", "Low", "Global services", "Subsea orders, backlog and margins"),
    "NOV": ("Upstream capex-linked", "Oilfield equipment", "Global equipment", "Mixed", "Global services", "Rig/equipment capex"),
    "HP": ("Upstream capex-linked", "Land driller", "U.S. shale drilling", "High", "Global services", "U.S. rig activity and dayrates"),
    "NBR": ("Upstream capex-linked", "Land driller", "Land drilling", "High", "Global services", "U.S./international rig activity"),
    "KOS": ("Oil & LNG-linked", "E&P", "Offshore exploration", "Low", "Global offshore", "Project execution, oil and LNG"),
    "MUR": ("Oil-linked", "E&P", "Offshore plus conventional", "Low", "Global offshore", "Oil and offshore project execution"),
    "VIST": ("Oil-linked", "E&P", "Argentina shale", "High", "Emerging markets", "Vaca Muerta productivity and Argentina policy"),
    "YPF": ("Oil-linked", "Integrated", "NOC / Argentina shale", "High", "Emerging markets", "Vaca Muerta and Argentina policy"),
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_return(series: pd.Series, start: pd.Timestamp, end: pd.Timestamp = CUTOFF) -> float:
    x = series[(series.index >= start) & (series.index <= end)].dropna()
    return np.nan if len(x) < 2 else float(x.iloc[-1] / x.iloc[0] - 1)


def max_drawdown(series: pd.Series, start: pd.Timestamp, end: pd.Timestamp = CUTOFF) -> float:
    x = series[(series.index >= start) & (series.index <= end)].dropna()
    return np.nan if len(x) < 2 else float((x / x.cummax() - 1).min())


def main() -> None:
    P.mkdir(parents=True, exist_ok=True)
    holdings = pd.read_csv(RAW / "ixc_holdings.csv", skiprows=9)
    holdings = holdings[holdings["Asset Class"].eq("Equity")].copy()
    holdings["source"] = "IXC current holding"
    holdings["ixc_weight_pct"] = pd.to_numeric(holdings["Weight (%)"], errors="coerce")
    base = holdings[["Ticker", "Name", "Location", "Market Currency", "source", "ixc_weight_pct"]].rename(
        columns={"Ticker": "ticker", "Name": "name", "Location": "location", "Market Currency": "currency"})
    sat = pd.DataFrame(SATELLITES, columns=["ticker", "name", "location", "currency"])
    sat["source"] = "satellite expression"
    sat["ixc_weight_pct"] = np.nan
    universe = pd.concat([base, sat], ignore_index=True).drop_duplicates("ticker", keep="first")
    universe["yahoo_ticker"] = universe.ticker.map(YF_MAP).fillna(universe.ticker)
    labels = ["primary_commodity", "value_chain", "production_model", "fracking_exposure", "geography_bucket", "dominant_driver"]
    for i, label in enumerate(labels):
        universe[label] = universe.ticker.map(lambda t: TAX.get(t, ("Unknown",) * 6)[i])
    universe["taxonomy_complete"] = universe.primary_commodity.ne("Unknown")

    fx_tickers = sorted({x[0] for x in FX.values() if x[0]})
    symbols = sorted(set(universe.yahoo_ticker) | {"IXC", "SPY", "XLE", "XOP", "OIH", "AMLP", "CRAK", "FCG", "USO", "BNO", "UNG"} | set(fx_tickers))
    raw = yf.download(symbols, start="2024-12-20", end="2026-07-26", auto_adjust=False, actions=False, progress=False, threads=True)
    adj = raw["Adj Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Adj Close"]]
    adj.index = pd.to_datetime(adj.index).tz_localize(None)
    usd = pd.DataFrame(index=adj.index)
    failures = []
    for row in universe.itertuples(index=False):
        if row.yahoo_ticker not in adj or adj[row.yahoo_ticker].dropna().empty:
            failures.append(row.ticker)
            continue
        series = adj[row.yahoo_ticker].astype(float)
        fx_ticker, scale = FX.get(row.currency, (None, 1.0))
        if fx_ticker:
            fx = adj[fx_ticker].reindex(adj.index).ffill(limit=5)
            series = series * fx * scale
        usd[row.ticker] = series
    for ticker in ["IXC", "SPY", "XLE", "XOP", "OIH", "AMLP", "CRAK", "FCG", "USO", "BNO", "UNG"]:
        usd[ticker] = adj[ticker]
    usd.to_csv(P / "usd_adjusted_prices.csv", index_label="date")

    rows = []
    for row in universe.itertuples(index=False):
        series = usd[row.ticker] if row.ticker in usd else pd.Series(dtype=float)
        local = adj[row.yahoo_ticker] if row.yahoo_ticker in adj else pd.Series(dtype=float)
        r25 = first_return(series, START, pd.Timestamp("2025-12-31"))
        r26 = first_return(series, pd.Timestamp("2025-12-31"))
        rall = first_return(series, START)
        l25 = first_return(local, START, pd.Timestamp("2025-12-31"))
        l26 = first_return(local, pd.Timestamp("2025-12-31"))
        lall = first_return(local, START)
        rows.append({
            **row._asdict(),
            "return_2025": r25, "return_2026_ytd": r26, "return_2025_current": rall,
            "local_return_2025": l25, "local_return_2026_ytd": l26, "local_return_2025_current": lall,
            "fx_translation_2025_current": np.nan if pd.isna(rall) or pd.isna(lall) else (1 + rall) / (1 + lall) - 1,
            "return_since_breakout": first_return(series, BREAKOUT),
            "max_drawdown_2025_current": max_drawdown(series, START),
            "annualized_volatility": float(series.loc[series.index >= START].pct_change(fill_method=None).std() * np.sqrt(252)) if series.notna().sum() > 30 else np.nan,
        })
    performance = pd.DataFrame(rows)
    performance.to_csv(P / "company_cross_section.csv", index=False)

    group_rows = []
    for dimension in ["primary_commodity", "value_chain", "production_model", "fracking_exposure", "geography_bucket"]:
        for group, part in performance[performance.return_2025_current.notna()].groupby(dimension):
            for window, col in [("2025", "return_2025"), ("2026_ytd", "return_2026_ytd"), ("2025_current", "return_2025_current")]:
                x = part[col].dropna()
                if x.empty:
                    continue
                ixc_part = part[part.source.eq("IXC current holding") & part.ixc_weight_pct.notna() & part[col].notna()]
                weighted = np.nan if ixc_part.empty else float(np.average(ixc_part[col], weights=ixc_part.ixc_weight_pct))
                group_rows.append({
                    "dimension": dimension, "group": group, "window": window, "n": len(x),
                    "ixc_member_n": int(ixc_part.shape[0]), "median_return": x.median(), "mean_return": x.mean(),
                    "positive_rate": (x > 0).mean(), "weighted_current_holdings_return": weighted,
                    "median_max_drawdown": part.loc[x.index, "max_drawdown_2025_current"].median(),
                    "median_fx_translation_2025_current": part.loc[x.index, "fx_translation_2025_current"].median(),
                    "robust_sample": len(x) >= 3,
                })
    pd.DataFrame(group_rows).to_csv(P / "group_performance.csv", index=False)

    composition_rows = []
    ixc_members = performance[performance.source.eq("IXC current holding") & performance.ixc_weight_pct.notna()]
    for dimension in ["primary_commodity", "value_chain", "production_model", "fracking_exposure", "geography_bucket"]:
        for group, part in ixc_members.groupby(dimension):
            valid = part.dropna(subset=["return_2025_current"])
            group_weight = float(part.ixc_weight_pct.sum())
            weighted_return = np.nan if valid.empty else float(np.average(valid.return_2025_current, weights=valid.ixc_weight_pct))
            composition_rows.append({"dimension": dimension, "group": group, "current_ixc_weight_pct": group_weight,
                                     "current_weighted_return_2025_current": weighted_return,
                                     "current_weight_contribution_proxy_pct": group_weight / 100 * weighted_return,
                                     "members": "|".join(part.sort_values("ixc_weight_pct", ascending=False).ticker)})
    pd.DataFrame(composition_rows).to_csv(P / "ixc_composition_proxy.csv", index=False)

    benchmarks = []
    for ticker in ["IXC", "SPY", "XLE", "XOP", "OIH", "AMLP", "CRAK", "FCG", "USO", "BNO", "UNG"]:
        series = usd[ticker]
        benchmarks.append({"ticker": ticker, "return_2025": first_return(series, START, pd.Timestamp("2025-12-31")),
                           "return_2026_ytd": first_return(series, pd.Timestamp("2025-12-31")),
                           "return_2025_current": first_return(series, START), "max_drawdown": max_drawdown(series, START)})
    pd.DataFrame(benchmarks).to_csv(P / "benchmark_performance.csv", index=False)
    performance.sort_values("return_2025_current", ascending=False).to_csv(P / "company_rankings.csv", index=False)
    universe.to_csv(P / "company_taxonomy.csv", index=False)

    manifest = {
        "generated_at": datetime.now(UTC).isoformat(), "start": str(START.date()), "cutoff": str(CUTOFF.date()),
        "breakout_window_start": str(BREAKOUT.date()), "anchor": "IXC", "benchmark": "SPY",
        "ixc_holdings_as_of": "2026-07-23", "ixc_holdings_sha256": sha(RAW / "ixc_holdings.csv"),
        "universe_count": int(len(universe)), "ixc_members": int(base.shape[0]), "satellites": int(sat.shape[0]),
        "taxonomy_complete": int(universe.taxonomy_complete.sum()), "price_failures": failures,
        "method": "Local adjusted closes converted to USD using daily Yahoo FX. GBP-listed prices are converted from pence before FX. Group results use medians/means; current IXC weights are only a composition proxy, not historical contribution weights.",
        "limitations": [
            "Current IXC holdings introduce survivorship and end-weight bias; they are not historical contribution weights.",
            "Satellite expressions are deliberately outside IXC and are not used to reconstruct IXC returns.",
            "Taxonomy assigns one primary label to diversified companies and therefore simplifies mixed exposures.",
            "Yahoo adjusted prices and FX can revise and non-synchronous global closes create small timing differences.",
        ],
    }
    (P / "cross_section_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
