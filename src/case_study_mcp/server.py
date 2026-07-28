"""Local MCP server providing reproducible yfinance price-data tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .metrics import calculate_metrics
from .storage import (
    create_equal_weighted_return_index as create_saved_equal_weighted_return_index,
    fetch_and_save_prices,
    list_saved_datasets,
    load_saved_prices,
    load_saved_return_index,
    save_metrics,
)

mcp = FastMCP("case-study-yfinance")


@mcp.tool()
def download_price_history(
    ticker: str,
    start: str,
    end: str,
    interval: str = "1d",
    refresh: bool = False,
) -> dict:
    """Download, validate, and save one ticker's price history from yfinance.

    `start` and `end` must be YYYY-MM-DD. The end date follows yfinance's
    exclusive-date convention. Existing matching datasets are returned from
    the local cache unless `refresh` is true.
    """
    return fetch_and_save_prices(ticker, start, end, interval, refresh)


@mcp.tool()
def calculate_price_metrics(
    ticker: str,
    start: str,
    end: str,
    interval: str = "1d",
    risk_free_rate: float = 0.0,
) -> dict:
    """Calculate standardized return and risk metrics from a saved dataset.

    Results use Adj Close when present, otherwise Close. `risk_free_rate` is
    annualized decimal form, for example 0.04 for 4%.
    """
    prices, metadata = load_saved_prices(ticker, start, end, interval)
    metrics = calculate_metrics(prices, risk_free_rate)
    metrics_path = save_metrics(ticker, start, end, interval, metadata, metrics, risk_free_rate)
    return {"metadata": metadata, "metrics": metrics, "metrics_path": metrics_path}


@mcp.tool()
def create_equal_weighted_return_index(
    name: str,
    tickers: list[str],
    start: str,
    end: str,
    interval: str = "1d",
    refresh: bool = False,
) -> dict:
    """Create and save a daily rebalanced equal-weight return index.

    Downloads each component through the local yfinance cache. Components are
    equally weighted at every daily close; a component market holiday has a
    zero return for that day. Use `NEO.TO` for the Yahoo Finance listing of
    Neo Performance Materials (NEO CN).
    """
    return create_saved_equal_weighted_return_index(name, tickers, start, end, interval, refresh)


@mcp.tool()
def calculate_return_index_metrics(
    name: str,
    start: str,
    end: str,
    interval: str = "1d",
    risk_free_rate: float = 0.0,
) -> dict:
    """Calculate standardized metrics from a saved synthetic return index."""
    prices, metadata = load_saved_return_index(name, start, end, interval)
    metrics = calculate_metrics(prices, risk_free_rate)
    metrics_path = save_metrics(name, start, end, interval, metadata, metrics, risk_free_rate)
    return {"metadata": metadata, "metrics": metrics, "metrics_path": metrics_path}


@mcp.tool()
def list_price_datasets() -> list[dict]:
    """List all locally saved raw price datasets and their retrieval metadata."""
    return list_saved_datasets()


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
