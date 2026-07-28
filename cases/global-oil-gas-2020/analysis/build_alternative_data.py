#!/usr/bin/env python3
"""Download and transform positioning, inventory, balance, rig and China proxy data."""

from __future__ import annotations

import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import requests


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
PROCESSED = ROOT / "processed"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Vigil-AI-research/1.0 contact=local-research"})

DOWNLOADS = {
    "eia_us_crude_stocks.xls": "https://www.eia.gov/dnav/pet/hist_xls/WCESTUS1w.xls",
    "eia_brent_spot_daily.xls": "https://www.eia.gov/dnav/pet/hist_xls/RBRTEd.xls",
    "eia_wti_spot_daily.xls": "https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls",
    "eia_us_rig_activity_monthly.xls": "https://www.eia.gov/dnav/ng/xls/NG_ENR_DRILL_S1_M.xls",
    "eia_steo_monthly.xlsx": "https://www.eia.gov/outlooks/steo/xls/steo_m.xlsx",
    "eia_steo_chart_gallery.xlsx": "https://www.eia.gov/outlooks/steo/xls/chart-gallery.xlsx",
}


def digest(path: Path) -> str:
    h = hashlib.sha256(path.read_bytes())
    return h.hexdigest()


def download(url: str, path: Path) -> None:
    response = SESSION.get(url, timeout=60)
    response.raise_for_status()
    path.write_bytes(response.content)


def download_inputs() -> list[dict]:
    manifest = []
    for name, url in DOWNLOADS.items():
        path = RAW / name
        download(url, path)
        manifest.append({"path": f"raw/{name}", "url": url, "sha256": digest(path), "bytes": path.stat().st_size})
    for year in range(2020, 2027):
        name = f"ice_cot_{year}.csv"
        url = f"https://www.ice.com/publicdocs/futures/COTHist{year}.csv"
        path = RAW / name
        download(url, path)
        manifest.append({"path": f"raw/{name}", "url": url, "sha256": digest(path), "bytes": path.stat().st_size})
    return manifest


def cftc_wti() -> pd.DataFrame:
    endpoint = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
    params = {
        "$select": ",".join([
            "report_date_as_yyyy_mm_dd", "market_and_exchange_names", "open_interest_all",
            "m_money_positions_long_all", "m_money_positions_short_all", "m_money_positions_spread",
            "prod_merc_positions_long", "prod_merc_positions_short",
        ]),
        "$where": "cftc_contract_market_code='067651' and report_date_as_yyyy_mm_dd >= '2020-01-01T00:00:00.000'",
        "$order": "report_date_as_yyyy_mm_dd asc", "$limit": "10000",
    }
    response = SESSION.get(endpoint, params=params, timeout=60)
    response.raise_for_status()
    raw_path = RAW / "cftc_wti_disaggregated_futures_only.json"
    raw_path.write_bytes(response.content)
    data = pd.read_json(io.BytesIO(response.content))
    data["date"] = pd.to_datetime(data.report_date_as_yyyy_mm_dd)
    numeric = [c for c in data if c not in ["report_date_as_yyyy_mm_dd", "market_and_exchange_names", "date"]]
    data[numeric] = data[numeric].apply(pd.to_numeric, errors="coerce")
    data["managed_money_net"] = data.m_money_positions_long_all - data.m_money_positions_short_all
    data["managed_money_net_pct_oi"] = data.managed_money_net / data.open_interest_all
    data["producer_net"] = data.prod_merc_positions_long - data.prod_merc_positions_short
    return data.sort_values("date")


def ice_brent() -> pd.DataFrame:
    frames = []
    for year in range(2020, 2027):
        frame = pd.read_csv(RAW / f"ice_cot_{year}.csv")
        frame.columns = [str(c).strip() for c in frame.columns]
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True)
    # ICE publishes a disaggregated COT schema. Contract B is Brent; retain
    # futures-only so the series is comparable through time and to CFTC WTI.
    name_col = "Market_and_Exchange_Names"
    selected = data[
        data["CFTC_Commodity_Code"].astype(str).str.strip().eq("B")
        & data["FutOnly_or_Combined"].astype(str).str.strip().eq("FutOnly")
    ].copy()
    selected["date"] = pd.to_datetime(selected["As_of_Date_Form_MM/DD/YYYY"], errors="coerce")
    long_col = "M_Money_Positions_Long_All"
    short_col = "M_Money_Positions_Short_All"
    oi_col = "Open_Interest_All"
    selected["spec_long"] = pd.to_numeric(selected[long_col], errors="coerce")
    selected["spec_short"] = pd.to_numeric(selected[short_col], errors="coerce")
    selected["open_interest"] = pd.to_numeric(selected[oi_col], errors="coerce")
    selected["spec_net"] = selected.spec_long - selected.spec_short
    selected["spec_net_pct_oi"] = selected.spec_net / selected.open_interest
    return selected[["date", name_col, "open_interest", "spec_long", "spec_short", "spec_net", "spec_net_pct_oi"]].dropna(subset=["date"]).sort_values("date")


def add_position_stats(frame: pd.DataFrame, value: str) -> pd.DataFrame:
    out = frame.copy().sort_values("date")
    out["rolling_3y_percentile"] = out[value].rolling(156, min_periods=52).rank(pct=True)
    mean = out[value].rolling(156, min_periods=52).mean()
    std = out[value].rolling(156, min_periods=52).std()
    out["rolling_3y_zscore"] = (out[value] - mean) / std
    return out


def read_eia_history(path: Path) -> pd.DataFrame:
    frame = pd.read_excel(path, sheet_name="Data 1", skiprows=2)
    frame = frame.iloc[:, :2].copy()
    frame.columns = ["date", "value"]
    frame["date"] = pd.to_datetime(frame.date, errors="coerce")
    frame["value"] = pd.to_numeric(frame.value, errors="coerce")
    return frame.dropna().sort_values("date")


def inventory_metrics() -> pd.DataFrame:
    stocks = read_eia_history(RAW / "eia_us_crude_stocks.xls")
    stocks = stocks[stocks.date >= "2015-01-01"].copy()
    stocks["five_year_weekly_avg"] = stocks.set_index("date").value.shift(52).rolling(52 * 5, min_periods=52 * 3).mean().values
    stocks["vs_five_year_avg"] = stocks.value - stocks.five_year_weekly_avg
    stocks["yoy_change"] = stocks.value.diff(52)
    return stocks


def price_series() -> pd.DataFrame:
    brent = read_eia_history(RAW / "eia_brent_spot_daily.xls").rename(columns={"value": "brent_spot"})
    wti = read_eia_history(RAW / "eia_wti_spot_daily.xls").rename(columns={"value": "wti_spot"})
    data = brent.merge(wti, on="date", how="outer").sort_values("date")
    data["brent_wti_spread"] = data.brent_spot - data.wti_spot
    return data[data.date >= "2015-01-01"]


def rig_data() -> pd.DataFrame:
    frame = pd.read_excel(RAW / "eia_us_rig_activity_monthly.xls", sheet_name="Data 1", skiprows=2)
    frame = frame.rename(columns={frame.columns[0]: "date"})
    frame["date"] = pd.to_datetime(frame.date, errors="coerce")
    frame = frame.dropna(subset=["date"])
    return frame[frame.date >= "2015-01-01"]


def steo_world_balance() -> pd.DataFrame:
    """Extract the world balance and OECD inventory rows from STEO table 3a."""
    frame = pd.read_excel(RAW / "eia_steo_monthly.xlsx", sheet_name="3atab", header=None)
    years = pd.to_numeric(frame.iloc[2, 2:], errors="coerce").ffill().astype("Int64")
    months = frame.iloc[3, 2:].astype(str).str.strip()
    dates = pd.to_datetime(years.astype(str) + "-" + months, format="%Y-%b", errors="coerce")
    wanted = {
        "papr_world": "world_supply_mbd",
        "patc_world": "world_consumption_mbd",
        "patc_ch": "china_consumption_mbd",
        "t3_stchange_world": "world_net_withdrawals_mbd",
        "pasc_oecd_t3": "oecd_commercial_inventory_mmbbl",
    }
    out = pd.DataFrame({"date": dates.to_numpy()})
    codes = frame.iloc[:, 0].astype(str)
    for code, label in wanted.items():
        row = frame.loc[codes.eq(code)].iloc[0, 2:]
        out[label] = pd.to_numeric(row, errors="coerce").to_numpy()
    out["supply_less_consumption_mbd"] = out.world_supply_mbd - out.world_consumption_mbd
    out["status"] = np.where(out.date <= pd.Timestamp("2026-06-30"), "historical/estimate", "EIA forecast")
    return out.dropna(subset=["date"]).sort_values("date")


def china_proxy() -> pd.DataFrame:
    # Imports are GACC observations reported by OPEC/Reuters; production and runs are NBS.
    # 7.33 barrels per metric tonne is a transparent broad crude conversion, not grade-specific.
    data = pd.DataFrame([
        {"month": "2026-04-01", "imports_mbd": 9.37, "production_million_tonnes": 17.94,
         "runs_million_tonnes": 54.65, "days": 30, "import_source": "GACC via Reuters",
         "nbs_source": "https://www.stats.gov.cn/english/PressRelease/202605/t20260519_1963756.html"},
        {"month": "2026-05-01", "imports_mbd": 7.80, "production_million_tonnes": 18.57,
         "runs_million_tonnes": 53.72, "days": 31, "import_source": "GACC via OPEC MOMR",
         "nbs_source": "https://www.stats.gov.cn/english/PressRelease/202606/t20260617_1963970.html"},
        {"month": "2026-06-01", "imports_mbd": 7.12, "production_million_tonnes": 18.12,
         "runs_million_tonnes": 51.24, "days": 30, "import_source": "GACC via Reuters",
         "nbs_source": "https://www.stats.gov.cn/english/PressRelease/202607/t20260717_1964155.html"},
    ])
    data["month"] = pd.to_datetime(data.month)
    data["production_mbd"] = data.production_million_tonnes * 7.33 / data.days
    data["runs_mbd"] = data.runs_million_tonnes * 7.33 / data.days
    data["apparent_crude_balance_mbd"] = data.imports_mbd + data.production_mbd - data.runs_mbd
    data["proxy_limit"] = "Excludes crude exports, processing gains/losses, refinery coverage differences and other liquids; direction only."
    return data


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    files = download_inputs()
    wti = add_position_stats(cftc_wti(), "managed_money_net_pct_oi")
    brent = add_position_stats(ice_brent(), "spec_net_pct_oi")
    inventory = inventory_metrics()
    prices = price_series()
    rigs = rig_data()
    steo = steo_world_balance()
    china = china_proxy()
    wti.to_csv(PROCESSED / "cftc_wti_positioning.csv", index=False)
    brent.to_csv(PROCESSED / "ice_brent_positioning.csv", index=False)
    inventory.to_csv(PROCESSED / "eia_us_crude_inventory.csv", index=False)
    prices.to_csv(PROCESSED / "eia_brent_wti_spot.csv", index=False)
    rigs.to_csv(PROCESSED / "eia_us_rig_activity.csv", index=False)
    steo.to_csv(PROCESSED / "eia_steo_world_balance.csv", index=False)
    china.to_csv(PROCESSED / "china_apparent_crude_balance_proxy.csv", index=False)
    summary = {
        "generated_at": datetime.now(UTC).isoformat(), "raw_files": files,
        "latest": {
            "wti_cot": wti.tail(1).to_dict("records"), "brent_cot": brent.tail(1).to_dict("records"),
            "us_crude_inventory": inventory.tail(1).to_dict("records"),
            "oil_spot": prices.dropna(subset=["brent_spot", "wti_spot"]).tail(1).to_dict("records"),
            "steo_balance": steo.tail(1).to_dict("records"),
            "china_proxy": china.tail(1).to_dict("records"),
        },
        "positioning_method": "WTI uses CFTC disaggregated futures-only managed-money net; Brent uses ICE futures-only non-commercial net. Each is divided by open interest and scored versus a rolling 156-week history.",
        "limitations": [
            "CFTC and ICE trader taxonomies are not identical; compare percentiles within each contract, not raw levels across contracts.",
            "COT is Tuesday positioning released later in the week and is not a real-time flow measure.",
            "EIA weekly U.S. stocks are one region and can move with exports, refinery maintenance and SPR policy.",
            "STEO observations after July 2026 are forecasts, not realized inventory data.",
            "China publishes no complete timely strategic-plus-commercial crude inventory series; the apparent-balance proxy is directional and not a stock-level estimate.",
        ],
    }
    (PROCESSED / "alternative_data_manifest.json").write_text(json.dumps(summary, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(summary["latest"], indent=2, default=str))


if __name__ == "__main__":
    main()
