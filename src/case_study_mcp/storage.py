"""Validated, reproducible on-disk storage for yfinance downloads."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import yfinance as yf

from .metrics import build_daily_rebalanced_equal_weight_index

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"


def dataset_key(ticker: str, start: str, end: str, interval: str) -> str:
    safe_ticker = re.sub(r"[^A-Za-z0-9._-]+", "_", ticker.upper())
    return f"{safe_ticker}__{start}__{end}__{interval}"


def dataset_paths(ticker: str, start: str, end: str, interval: str) -> tuple[Path, Path]:
    key = dataset_key(ticker, start, end, interval)
    return RAW_DATA_DIR / f"{key}.csv", RAW_DATA_DIR / f"{key}.metadata.json"


def _flatten_columns(frame: pd.DataFrame) -> pd.DataFrame:
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = [str(column[0]) for column in frame.columns]
    return frame


def _validate_prices(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        raise ValueError("yfinance returned no price observations for the requested window.")
    frame = _flatten_columns(frame.copy())
    frame.index = pd.to_datetime(frame.index, utc=True).tz_convert(None)
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    price_column = "Adj Close" if "Adj Close" in frame.columns else "Close"
    if price_column not in frame.columns:
        raise ValueError("Downloaded data does not contain an adjusted or closing price column.")
    valid_prices = pd.to_numeric(frame[price_column], errors="coerce")
    if valid_prices.dropna().empty or (valid_prices.dropna() <= 0).any():
        raise ValueError("Downloaded data does not contain valid positive prices.")
    return frame


def fetch_and_save_prices(
    ticker: str,
    start: str,
    end: str,
    interval: str = "1d",
    refresh: bool = False,
) -> dict[str, str | int | bool]:
    """Download one ticker, validate it, and persist the raw response plus metadata."""
    csv_path, metadata_path = dataset_paths(ticker, start, end, interval)
    if csv_path.exists() and metadata_path.exists() and not refresh:
        metadata = json.loads(metadata_path.read_text())
        return {"status": "cached", "csv_path": str(csv_path), **metadata}

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = yf.download(
        tickers=ticker,
        start=start,
        end=end,
        interval=interval,
        auto_adjust=False,
        actions=False,
        progress=False,
        threads=False,
    )
    frame = _validate_prices(downloaded)
    price_column = "Adj Close" if "Adj Close" in frame.columns else "Close"
    frame.to_csv(csv_path, index_label="Date")
    metadata: dict[str, str | int | bool] = {
        "ticker": ticker.upper(),
        "requested_start": start,
        "requested_end": end,
        "interval": interval,
        "source": "yfinance",
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "actual_start": frame.index.min().date().isoformat(),
        "actual_end": frame.index.max().date().isoformat(),
        "row_count": int(len(frame)),
        "return_price_column": price_column,
        "used_close_fallback": price_column == "Close",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
    return {"status": "downloaded", "csv_path": str(csv_path), **metadata}


def load_saved_prices(ticker: str, start: str, end: str, interval: str = "1d") -> tuple[pd.Series, dict]:
    """Load the saved return-price series and its retrieval metadata."""
    csv_path, metadata_path = dataset_paths(ticker, start, end, interval)
    if not csv_path.exists() or not metadata_path.exists():
        raise FileNotFoundError("No saved dataset matches this ticker, range, and interval.")
    metadata = json.loads(metadata_path.read_text())
    frame = pd.read_csv(csv_path, index_col="Date", parse_dates=True)
    column = metadata["return_price_column"]
    return pd.to_numeric(frame[column], errors="coerce"), metadata


def return_index_paths(name: str, start: str, end: str, interval: str) -> tuple[Path, Path]:
    key = dataset_key(name, start, end, interval)
    return PROCESSED_DATA_DIR / f"{key}.csv", PROCESSED_DATA_DIR / f"{key}.metadata.json"


def save_metrics(
    asset_name: str,
    start: str,
    end: str,
    interval: str,
    source_metadata: dict,
    metrics: dict,
    risk_free_rate: float,
) -> str:
    """Persist a metric result with enough context to reproduce it."""
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{dataset_key(asset_name, start, end, interval)}__metrics.json"
    path = PROCESSED_DATA_DIR / filename
    payload = {
        "asset_name": asset_name,
        "risk_free_rate": risk_free_rate,
        "source_metadata": source_metadata,
        "metrics": metrics,
        "calculation": "daily adjusted-price returns; 252 trading days per year",
    }
    path.write_text(json.dumps(payload, indent=2) + "\n")
    return str(path)


def create_equal_weighted_return_index(
    name: str,
    tickers: list[str],
    start: str,
    end: str,
    interval: str = "1d",
    refresh: bool = False,
) -> dict:
    """Persist a daily rebalanced equal-weight return index from saved components."""
    if len(tickers) < 2:
        raise ValueError("An equal-weight index requires at least two tickers.")
    index_path, metadata_path = return_index_paths(name, start, end, interval)
    if index_path.exists() and metadata_path.exists() and not refresh:
        metadata = json.loads(metadata_path.read_text())
        return {"status": "cached", "csv_path": str(index_path), **metadata}

    component_metadata = []
    component_prices = {}
    for ticker in tickers:
        component_metadata.append(fetch_and_save_prices(ticker, start, end, interval, refresh))
        prices, _ = load_saved_prices(ticker, start, end, interval)
        component_prices[ticker.upper()] = prices

    index = build_daily_rebalanced_equal_weight_index(pd.DataFrame(component_prices))
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    index.to_frame().to_csv(index_path, index_label="Date")
    metadata = {
        "name": name,
        "construction": "daily_rebalanced_equal_weight_return_index",
        "components": [ticker.upper() for ticker in tickers],
        "requested_start": start,
        "requested_end": end,
        "interval": interval,
        "source": "yfinance",
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "actual_start": index.index.min().date().isoformat(),
        "actual_end": index.index.max().date().isoformat(),
        "row_count": int(len(index)),
        "component_datasets": component_metadata,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
    return {"status": "created", "csv_path": str(index_path), **metadata}


def load_saved_return_index(name: str, start: str, end: str, interval: str = "1d") -> tuple[pd.Series, dict]:
    """Load a persisted synthetic return index and its construction metadata."""
    index_path, metadata_path = return_index_paths(name, start, end, interval)
    if not index_path.exists() or not metadata_path.exists():
        raise FileNotFoundError("No saved return index matches this name, range, and interval.")
    metadata = json.loads(metadata_path.read_text())
    frame = pd.read_csv(index_path, index_col="Date", parse_dates=True)
    return pd.to_numeric(frame["Equal Weighted Return Index"], errors="coerce"), metadata


def list_saved_datasets() -> list[dict]:
    """List available datasets from metadata rather than filename inference."""
    if not RAW_DATA_DIR.exists():
        return []
    datasets = []
    for path in sorted(RAW_DATA_DIR.glob("*.metadata.json")):
        metadata = json.loads(path.read_text())
        datasets.append({"csv_path": str(path.with_suffix("").with_suffix(".csv")), **metadata})
    return datasets
