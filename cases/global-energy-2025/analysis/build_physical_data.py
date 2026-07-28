#!/usr/bin/env python3
"""Build the 2025-current physical, refining, LNG and positioning dashboard."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
P = ROOT / "processed"


def steo_series(sheet: str, codes: dict[str, str]) -> pd.DataFrame:
    frame = pd.read_excel(RAW / "eia_steo_monthly.xlsx", sheet_name=sheet, header=None)
    years = pd.to_numeric(frame.iloc[2, 2:], errors="coerce").ffill().astype("Int64")
    months = frame.iloc[3, 2:].astype(str).str.strip()
    dates = pd.to_datetime(years.astype(str) + "-" + months, format="%Y-%b", errors="coerce")
    out = pd.DataFrame({"date": dates.to_numpy()})
    labels = frame.iloc[:, 0].astype(str)
    for code, name in codes.items():
        out[name] = pd.to_numeric(frame.loc[labels.eq(code)].iloc[0, 2:], errors="coerce").to_numpy()
    return out.dropna(subset=["date"]).sort_values("date")


def main() -> None:
    P.mkdir(parents=True, exist_ok=True)
    fred_url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO,DGASNYH,DHOILNYH&cosd=2024-12-20&coed=2026-07-24"
    fred_path = RAW / "fred_crack_inputs.csv"
    if not fred_path.exists() or fred_path.stat().st_size < 1000:
        response = requests.get(fred_url, headers={"User-Agent": "Vigil-AI-research/1.0"}, timeout=60)
        response.raise_for_status()
        fred_path.write_bytes(response.content)
    crack = pd.read_csv(RAW / "fred_crack_inputs.csv")
    if "observation_date" in crack.columns:
        crack = crack.rename(columns={"observation_date": "DATE"})
    crack["DATE"] = pd.to_datetime(crack.DATE)
    for col in ["DCOILWTICO", "DGASNYH", "DHOILNYH"]:
        crack[col] = pd.to_numeric(crack[col], errors="coerce")
    # Two gasoline barrels plus one distillate barrel less three WTI barrels, divided by three.
    crack["three_two_one_crack_usd_per_bbl"] = (2 * crack.DGASNYH * 42 + crack.DHOILNYH * 42 - 3 * crack.DCOILWTICO) / 3
    crack.to_csv(P / "fred_321_crack_proxy.csv", index=False)

    gas = steo_series("5atab", {"NGPRPUS": "us_dry_gas_production_bcfd", "NGEXPUS_LNG": "us_lng_exports_bcfd"})
    gas["status"] = np.where(gas.date <= pd.Timestamp("2026-06-30"), "historical/estimate", "EIA forecast")
    gas.to_csv(P / "eia_steo_us_gas_lng.csv", index=False)

    wti = pd.read_csv(P / "cftc_wti_positioning.csv", parse_dates=["date"])
    brent = pd.read_csv(P / "ice_brent_positioning.csv", parse_dates=["date"])
    inventory = pd.read_csv(P / "eia_us_crude_inventory.csv", parse_dates=["date"])
    world = pd.read_csv(P / "eia_steo_world_balance.csv", parse_dates=["date"])
    china = pd.read_csv(P / "china_apparent_crude_balance_proxy.csv", parse_dates=["month"])
    rigs = pd.read_csv(P / "eia_us_rig_activity.csv", parse_dates=["date"])

    crack_2025 = crack[(crack.DATE >= "2025-01-01") & (crack.DATE <= "2025-12-31")].three_two_one_crack_usd_per_bbl
    crack_2026 = crack[crack.DATE >= "2026-01-01"].three_two_one_crack_usd_per_bbl
    gas_start = gas.loc[gas.date.eq(pd.Timestamp("2025-01-01"))].iloc[0]
    gas_end = gas.loc[gas.date.eq(pd.Timestamp("2025-12-01"))].iloc[0]
    world["quarter"] = world.date.dt.to_period("Q")
    q = world[world.date >= "2026-01-01"].groupby("quarter").world_net_withdrawals_mbd.mean()
    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "crack_proxy": {"2025_average_usd_per_bbl": float(crack_2025.mean()), "2025_q4_average": float(crack[(crack.DATE >= "2025-10-01") & (crack.DATE <= "2025-12-31")].three_two_one_crack_usd_per_bbl.mean()), "2026_ytd_average": float(crack_2026.mean()), "latest": float(crack.dropna(subset=["three_two_one_crack_usd_per_bbl"]).iloc[-1].three_two_one_crack_usd_per_bbl)},
        "lng": {"jan_2025_exports_bcfd": float(gas_start.us_lng_exports_bcfd), "dec_2025_exports_bcfd": float(gas_end.us_lng_exports_bcfd), "growth": float(gas_end.us_lng_exports_bcfd / gas_start.us_lng_exports_bcfd - 1), "dry_gas_production_growth": float(gas_end.us_dry_gas_production_bcfd / gas_start.us_dry_gas_production_bcfd - 1)},
        "positioning": {"wti_latest_date": str(wti.iloc[-1].date.date()), "wti_net_pct_oi": float(wti.iloc[-1].managed_money_net_pct_oi), "wti_3y_percentile": float(wti.iloc[-1].rolling_3y_percentile), "brent_latest_date": str(brent.iloc[-1].date.date()), "brent_net_pct_oi": float(brent.iloc[-1].spec_net_pct_oi), "brent_3y_percentile": float(brent.iloc[-1].rolling_3y_percentile)},
        "inventories": {"us_latest_date": str(inventory.iloc[-1].date.date()), "us_commercial_mmbbl": float(inventory.iloc[-1].value / 1000), "us_vs_5y_mmbbl": float(inventory.iloc[-1].vs_five_year_avg / 1000), "q2_2026_world_draw_mbd": float(q.loc[pd.Period("2026Q2")]), "q3_2026_world_draw_mbd": float(q.loc[pd.Period("2026Q3")]), "q4_2026_world_build_mbd": float(-q.loc[pd.Period("2026Q4")]), "forecast_2027_build_mbd": float(-q[q.index.year == 2027].mean())},
        "china": china[["month", "imports_mbd", "runs_mbd", "apparent_crude_balance_mbd"]].to_dict("records"),
        "rigs": {"post_2020_peak": int(rigs.loc[rigs.loc[rigs.date >= "2020-01-01"].iloc[:, 1].idxmax()].iloc[1]), "may_2026": int(rigs.iloc[-1].iloc[1])},
        "limitations": ["The 3-2-1 crack is a simplified New York Harbor product proxy and not a company-specific realized margin.", "STEO after June 2026 is forecast.", "COT positions are lagged Tuesday observations.", "China apparent balance is directional and not a complete inventory measure."],
    }
    (P / "physical_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
