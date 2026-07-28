"""Return and risk calculations using a saved daily price series."""

from __future__ import annotations

import math

import pandas as pd

TRADING_DAYS_PER_YEAR = 252


def build_daily_rebalanced_equal_weight_index(component_prices: pd.DataFrame) -> pd.Series:
    """Build a 100-based index from equally weighted daily component returns.

    The basket starts once every component has an observed price. On a market
    holiday for one component, its daily return is treated as zero rather than
    dropping the entire portfolio observation.
    """
    if component_prices.empty or component_prices.shape[1] < 2:
        raise ValueError("At least two component price series are required.")
    prices = component_prices.apply(pd.to_numeric, errors="coerce").sort_index()
    first_valid_dates = prices.apply(pd.Series.first_valid_index)
    if first_valid_dates.isna().any():
        missing = ", ".join(first_valid_dates[first_valid_dates.isna()].index)
        raise ValueError(f"No valid prices are available for: {missing}.")
    start_date = max(first_valid_dates)
    prices = prices.loc[start_date:]
    if len(prices) < 2:
        raise ValueError("The component series do not have enough overlapping history.")
    returns = prices.pct_change(fill_method=None).iloc[1:].fillna(0.0)
    if not returns.index.is_monotonic_increasing:
        raise ValueError("Component prices must be chronological.")
    index = (1 + returns.mean(axis=1)).cumprod() * 100
    index.name = "Equal Weighted Return Index"
    return index


def calculate_metrics(prices: pd.Series, risk_free_rate: float = 0.0) -> dict[str, float | int | None]:
    """Calculate standard metrics from a chronological adjusted-price series."""
    clean_prices = pd.to_numeric(prices, errors="coerce").dropna()
    if len(clean_prices) < 2:
        raise ValueError("At least two valid price observations are required.")
    if (clean_prices <= 0).any():
        raise ValueError("Price observations must be positive.")

    daily_returns = clean_prices.pct_change().dropna()
    years = len(daily_returns) / TRADING_DAYS_PER_YEAR
    total_return = clean_prices.iloc[-1] / clean_prices.iloc[0] - 1
    annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else None
    annualized_volatility = daily_returns.std(ddof=1) * math.sqrt(TRADING_DAYS_PER_YEAR)
    excess_return = annualized_return - risk_free_rate if annualized_return is not None else None
    sharpe_ratio = (
        excess_return / annualized_volatility
        if annualized_volatility > 0 and excess_return is not None
        else None
    )
    drawdowns = clean_prices / clean_prices.cummax() - 1

    return {
        "observations": int(len(clean_prices)),
        "total_return": round(float(total_return), 6),
        "annualized_return": round(float(annualized_return), 6) if annualized_return is not None else None,
        "annualized_volatility": round(float(annualized_volatility), 6),
        "sharpe_ratio": round(float(sharpe_ratio), 6) if sharpe_ratio is not None else None,
        "maximum_drawdown": round(float(drawdowns.min()), 6),
    }
