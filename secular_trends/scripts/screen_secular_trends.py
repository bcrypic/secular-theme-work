"""Screen ETFs for maximized, risk-adjusted secular-trend candidates."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import time

import numpy as np
import pandas as pd
import yfinance as yf

WORKSPACE = Path(__file__).resolve().parents[1]
DATA_DIR = WORKSPACE / "data"

TICKERS = """XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC
SMH SOXX XBI IBB XME COPX GDX GDXJ SLX REMX URA LIT XOP OIH FCG TAN ICLN
KRE KBE IAK ITA PPA XAR EUAD XHB ITB IYT JETS IGV FDN SKYY XRT
EWJ EWG EWU EWQ EWL EWC EWA EWP EWI EWD FXI MCHI ASHR KWEB EWY EWT INDA EPI EIDO EWM THD VNM EPHE
EWZ EWW ECH EPU ARGT ILF EZA TUR EPOL KSA UAE EGPT EWO GREK
EEM VWO EFA VEA IEMG EZU VGK AAXJ FM DBC GSG DBA CPER GLD SLV USO BNO UNG UUP FXE FXY CEW TLT IEF HYG LQD EMB EMLC""".split()

MIN_DAYS = 126
SHARPE_FLOOR = 1.0
TRADING_DAYS = 252

@dataclass
class Trend:
    ticker: str
    start: str
    end: str
    duration_trading_days: int
    duration_months: float
    total_return_pct: float
    annualized_return_pct: float
    annualized_vol_pct: float
    full_period_sharpe: float
    best_6m_sharpe: float
    max_drawdown_pct: float
    end_status: str
    overlap_group: str = ""

def sharpe(rets: pd.Series) -> float:
    vol = rets.std(ddof=1)
    if len(rets) < 2 or not np.isfinite(vol) or vol == 0:
        return np.nan
    return float(rets.mean() / vol * np.sqrt(TRADING_DAYS))

def whole_period_sharpe(prices: pd.Series, start: int, end: int) -> float:
    return sharpe(prices.iloc[start:end + 1].pct_change().dropna())

def maximize_seed(prices: pd.Series, seed_start: int, seed_end: int) -> tuple[int, int]:
    """Greedily extend a qualifying seed while whole-period Sharpe remains >= floor."""
    start, end = seed_start, seed_end
    changed = True
    while changed:
        changed = False
        if end + 1 < len(prices) and whole_period_sharpe(prices, start, end + 1) >= SHARPE_FLOOR:
            end += 1
            changed = True
        if start > 0 and whole_period_sharpe(prices, start - 1, end) >= SHARPE_FLOOR:
            start -= 1
            changed = True
    return start, end

def drawdown_and_status(prices: pd.Series) -> tuple[float, str]:
    rolling_peak = prices.cummax()
    dd = prices / rolling_peak - 1
    max_dd = float(dd.min())
    peak_pos = int(np.argmax(prices.to_numpy()))
    days_since_peak = len(prices) - 1 - peak_pos
    ann_vol = prices.pct_change().dropna().std(ddof=1) * np.sqrt(TRADING_DAYS)
    material_dd = max(0.15, 1.5 * ann_vol * np.sqrt(min(days_since_peak, MIN_DAYS) / TRADING_DAYS))
    terminal_dd = float(1 - prices.iloc[-1] / prices.iloc[: peak_pos + 1].max())
    if days_since_peak >= MIN_DAYS and terminal_dd >= material_dd:
        return max_dd, "confirmed_breakdown"
    if max_dd <= -material_dd:
        return max_dd, "correction_recovered"
    return max_dd, "intact_or_unconfirmed"

def extract_trends(ticker: str, prices: pd.Series) -> list[Trend]:
    prices = prices.dropna()
    if len(prices) < MIN_DAYS + 1:
        return []
    rets = prices.pct_change()
    rolling = rets.rolling(MIN_DAYS).apply(sharpe, raw=False)
    qualified_ends = np.flatnonzero((rolling >= SHARPE_FLOOR).to_numpy())
    if not len(qualified_ends):
        return []
    # Consecutive qualified windows form seeds.  Merge duplicate maximized ranges later.
    # A brief rolling-Sharpe breach is usually a correction, not a new theme.
    # Join seeds separated by <= one quarter before maximizing the full period.
    gaps = np.flatnonzero(np.diff(qualified_ends) > 63)
    blocks = np.split(qualified_ends, gaps + 1)
    ranges: set[tuple[int, int]] = set()
    for block in blocks:
        seed_start = max(0, int(block[0]) - MIN_DAYS)
        seed_end = int(block[-1])
        ranges.add(maximize_seed(prices, seed_start, seed_end))
    # Keep just the longest representative of each overlapping range cluster.
    # Otherwise near-identical seeds generate a large set of shifted duplicates.
    representatives = []
    for candidate in sorted(ranges):
        if not representatives or candidate[0] > representatives[-1][1]:
            representatives.append(candidate)
        elif candidate[1] - candidate[0] > representatives[-1][1] - representatives[-1][0]:
            representatives[-1] = candidate
    trends = []
    for start, end in representatives:
        p = prices.iloc[start:end + 1]
        r = p.pct_change().dropna()
        n = len(r)
        full_sharpe = sharpe(r)
        # Defensive recheck after range de-duplication: every reported record must
        # meet the whole-period definition, not merely have originated from a seed.
        if full_sharpe < SHARPE_FLOOR:
            continue
        total = p.iloc[-1] / p.iloc[0] - 1
        ann_return = (p.iloc[-1] / p.iloc[0]) ** (TRADING_DAYS / n) - 1
        max_dd, status = drawdown_and_status(p)
        trends.append(Trend(
            ticker, str(p.index[0].date()), str(p.index[-1].date()), n,
            round(n / 21, 1), round(total * 100, 1), round(ann_return * 100, 1),
            round(r.std(ddof=1) * np.sqrt(TRADING_DAYS) * 100, 1), round(full_sharpe, 2),
            round(rolling.iloc[start:end + 1].max(), 2), round(max_dd * 100, 1), status,
        ))
    return trends

def download() -> tuple[pd.DataFrame, list[str]]:
    frames, failures = [], []
    for i in range(0, len(TICKERS), 20):
        batch = TICKERS[i:i + 20]
        data = yf.download(batch, period="max", auto_adjust=True, progress=False, threads=True)
        close = data["Close"] if isinstance(data.columns, pd.MultiIndex) else data[["Close"]]
        for ticker in batch:
            if ticker in close.columns and close[ticker].notna().sum() > MIN_DAYS:
                frames.append(close[[ticker]])
            else:
                failures.append(ticker)
        time.sleep(0.5)
    return pd.concat(frames, axis=1), failures

def add_overlap_groups(df: pd.DataFrame) -> pd.DataFrame:
    # Direct overlap count is more useful than a transitive mega-cluster.
    starts = pd.to_datetime(df["start"]).to_numpy()
    ends = pd.to_datetime(df["end"]).to_numpy()
    labels, peers_column = [], []
    for i in range(len(df)):
        days = (np.minimum(ends[i], ends) - np.maximum(starts[i], starts)) / np.timedelta64(1, "D")
        matches = np.flatnonzero(days >= 90)
        matches = matches[matches != i]
        count = len(matches)
        labels.append(f"{count} other candidates" if count else "")
        peers = sorted(set(df.iloc[matches]["ticker"]))
        peers_column.append(", ".join(peers[:15]) + (f" +{len(peers)-15} more" if len(peers) > 15 else ""))
    df["overlap_group"] = labels
    df["overlap_tickers"] = peers_column
    return df

def main() -> None:
    prices, failures = download()
    trends = []
    for ticker in prices.columns:
        trends.extend(extract_trends(ticker, prices[ticker]))
    df = pd.DataFrame(asdict(t) for t in trends)
    df = add_overlap_groups(df).sort_values(["duration_trading_days", "full_period_sharpe"], ascending=False)
    DATA_DIR.mkdir(exist_ok=True)
    out = DATA_DIR / "secular_trend_candidates.csv"
    df.to_csv(out, index=False)
    (DATA_DIR / "secular_trend_unavailable_tickers.txt").write_text("\n".join(failures) + "\n")
    print(f"Downloaded {len(prices.columns)} of {len(TICKERS)} tickers; {len(df)} candidates.")
    print("Unavailable:", ", ".join(failures) if failures else "none")
    print(df.head(50).to_string(index=False))

if __name__ == "__main__":
    main()
