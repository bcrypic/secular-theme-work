import pandas as pd
import pytest

from case_study_mcp.metrics import build_daily_rebalanced_equal_weight_index, calculate_metrics


def test_calculate_metrics_for_rising_series():
    prices = pd.Series([100.0, 110.0, 121.0])

    result = calculate_metrics(prices)

    assert result["observations"] == 3
    assert result["total_return"] == pytest.approx(0.21)
    assert result["maximum_drawdown"] == 0.0


def test_calculate_metrics_requires_two_prices():
    with pytest.raises(ValueError, match="two valid"):
        calculate_metrics(pd.Series([100.0]))


def test_equal_weight_index_rebalances_daily():
    prices = pd.DataFrame(
        {
            "A": [100.0, 110.0, 110.0],
            "B": [100.0, 100.0, 110.0],
        },
        index=pd.date_range("2024-01-01", periods=3),
    )

    index = build_daily_rebalanced_equal_weight_index(prices)

    assert index.iloc[0] == pytest.approx(105.0)
    assert index.iloc[1] == pytest.approx(110.25)
