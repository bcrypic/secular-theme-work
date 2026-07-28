#!/usr/bin/env python3
"""Aggregate fixed-cohort stock returns into therapeutic-area evidence."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
PROCESSED = ROOT / "processed"
START = pd.Timestamp("2024-01-02")
BREAKOUT = pd.Timestamp("2025-08-22")


def trimmed_mean(values: pd.Series, trim: float = 0.10) -> float:
    data = np.sort(values.dropna().to_numpy(dtype=float))
    if not len(data):
        return np.nan
    cut = int(len(data) * trim)
    if cut and len(data) > 2 * cut:
        data = data[cut:-cut]
    return float(np.mean(data))


def group_stats(frame: pd.DataFrame, group_col: str, return_col: str,
                xbi_return: float, window: str) -> pd.DataFrame:
    rows = []
    for group, part in frame.groupby(group_col):
        values = part[return_col].dropna()
        if values.empty:
            continue
        rows.append({
            "window": window,
            "group": group,
            "n": int(len(values)),
            "median_return": float(values.median()),
            "mean_return": float(values.mean()),
            "trimmed_mean_return": trimmed_mean(values),
            "positive_rate": float((values > 0).mean()),
            "beat_xbi_rate": float((values > xbi_return).mean()),
            "three_positive_period_rate": float((part.loc[values.index, "positive_calendar_periods"] == 3).mean()),
            "median_max_drawdown": float(part.loc[values.index, "max_drawdown_since_2024_or_listing"].median()),
            "return_dispersion": float(values.std(ddof=0)),
            "robust_sample": bool(len(values) >= 5),
        })
    return pd.DataFrame(rows).sort_values(["robust_sample", "median_return"], ascending=[False, False])


def rank_rows(frame: pd.DataFrame, return_col: str, window: str) -> pd.DataFrame:
    keep = [
        "ticker", "name", "therapeutic_area", "maturity_bucket", return_col,
        "relative_to_xbi_since_2024" if window == "full_cycle" else "relative_to_xbi_since_breakout",
        "return_2024", "return_2025", "return_2026_ytd", "positive_calendar_periods",
        "max_drawdown_since_2024_or_listing", "largest_up_day", "largest_down_day",
        "current_weight_pct", "first_price_date", "identity_start",
    ]
    ranked = frame[keep].sort_values(return_col, ascending=False).copy()
    ranked.insert(0, "window", window)
    ranked.insert(1, "rank", range(1, len(ranked) + 1))
    return ranked


def main() -> None:
    data = pd.read_csv(PROCESSED / "classified_stock_performance.csv")
    data["identity_start"] = pd.to_datetime(data["identity_start"], errors="coerce")
    included = data[(data["include_in_subtheme_analysis"] == True) &
                    (data["cohort"] == "current_xbi_holding")].copy()

    full = included[(included["identity_start"] <= START) & included["return_since_2024"].notna()].copy()
    breakout = included[(included["identity_start"] <= BREAKOUT) & included["return_since_breakout"].notna()].copy()

    # Benchmark returns are embedded as relative-return arithmetic in every comparable row.
    xbi_full = float((full["return_since_2024"] - full["relative_to_xbi_since_2024"]).median())
    xbi_breakout = float((breakout["return_since_breakout"] - breakout["relative_to_xbi_since_breakout"]).median())

    therapeutic = pd.concat([
        group_stats(full, "therapeutic_area", "return_since_2024", xbi_full, "full_cycle"),
        group_stats(breakout, "therapeutic_area", "return_since_breakout", xbi_breakout, "post_breakout"),
    ], ignore_index=True)
    maturity = pd.concat([
        group_stats(full, "maturity_bucket", "return_since_2024", xbi_full, "full_cycle"),
        group_stats(breakout, "maturity_bucket", "return_since_breakout", xbi_breakout, "post_breakout"),
    ], ignore_index=True)
    therapeutic.to_csv(PROCESSED / "therapeutic_area_performance.csv", index=False)
    maturity.to_csv(PROCESSED / "maturity_performance.csv", index=False)

    rankings = pd.concat([
        rank_rows(full, "return_since_2024", "full_cycle"),
        rank_rows(breakout, "return_since_breakout", "post_breakout"),
    ], ignore_index=True)
    rankings.to_csv(PROCESSED / "top_stock_rankings.csv", index=False)

    new_listings = included[included["identity_start"] > START].copy()
    new_listings = new_listings[[
        "ticker", "name", "therapeutic_area", "maturity_bucket", "identity_start",
        "return_since_current_identity", "max_drawdown_since_2024_or_listing",
        "largest_up_day", "current_weight_pct",
    ]].sort_values("return_since_current_identity", ascending=False)
    new_listings.to_csv(PROCESSED / "new_listing_rankings.csv", index=False)

    persistent = full[(full["positive_calendar_periods"] == 3) &
                      (full["return_since_2024"] > xbi_full)].copy()
    persistent = persistent.sort_values("return_since_2024", ascending=False)
    persistent.to_csv(PROCESSED / "persistent_winners.csv", index=False)

    acquisition_exits = pd.DataFrame([
        {"ticker": "BPMC", "company": "Blueprint Medicines", "therapeutic_area": "Oncology / rare disease",
         "announcement": "2025-06-02", "buyer": "Sanofi", "headline_value_usd_bn": 9.1,
         "premium_pct": np.nan, "evidence": "Commercially de-risked asset; cash plus potential milestones",
         "source": "https://www.sanofi.com/en/media-room/press-releases/2025/2025-07-18-05-00-00-3117709"},
        {"ticker": "VRNA", "company": "Verona Pharma", "therapeutic_area": "Pulmonary",
         "announcement": "2025-07-09", "buyer": "Merck", "headline_value_usd_bn": 10.0,
         "premium_pct": np.nan, "evidence": "Approval-to-launch-to-acquisition path for Ohtuvayre",
         "source": "https://www.merck.com/news/merck-co-inc-rahway-n-j-usa-announces-second-quarter-2025-financial-results/"},
        {"ticker": "ETNB", "company": "89bio", "therapeutic_area": "Metabolic / liver",
         "announcement": "2025-09-18", "buyer": "Roche", "headline_value_usd_bn": 3.5,
         "premium_pct": 79.0, "evidence": "Phase 3 MASH scarcity; value includes contingent payments",
         "source": "https://www.roche.com/media/releases/med-cor-2025-09-18"},
        {"ticker": "AKRO", "company": "Akero Therapeutics", "therapeutic_area": "Metabolic / liver",
         "announcement": "2025-10-09", "buyer": "Novo Nordisk", "headline_value_usd_bn": 5.2,
         "premium_pct": np.nan, "evidence": "$4.7bn cash plus $0.5bn contingent value right",
         "source": "https://www.novonordisk.com/news-and-media/news-and-ir-materials/news-details.html?id=916433"},
        {"ticker": "NUVL", "company": "Nuvalent", "therapeutic_area": "Precision oncology",
         "announcement": "2026-06-09", "buyer": "GSK", "headline_value_usd_bn": 10.6,
         "premium_pct": 40.0, "evidence": "Two late-stage targeted oncology assets under FDA review",
         "source": "https://www.gsk.com/en-gb/media/press-releases/gsk-enters-agreement-to-acquire-nuvalent-inc/"},
    ])
    acquisition_exits.to_csv(PROCESSED / "acquisition_exits.csv", index=False)

    summary = {
        "fixed_cohorts": {
            "full_cycle": int(len(full)),
            "post_breakout": int(len(breakout)),
            "new_listings_or_new_identity": int(len(new_listings)),
        },
        "benchmark_returns": {"xbi_full_cycle": xbi_full, "xbi_post_breakout": xbi_breakout},
        "persistent_winners": int(len(persistent)),
        "methodology": [
            "Group rankings emphasize median return and breadth; means are retained to reveal right-tail skew.",
            "A therapeutic group needs at least five comparable stocks to be labeled robust.",
            "Current-company identity must exist by the window start; predecessor ticker history is excluded.",
            "Returns are adjusted-price returns and do not reconstruct historical ETF membership or contribution.",
        ],
    }
    (PROCESSED / "aggregate_manifest.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
