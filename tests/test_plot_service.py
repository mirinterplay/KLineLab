from __future__ import annotations

import pandas as pd
import pytest

from lab.plot import plot_kline, plot_stats_hist, summarize_plot_input


def _df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-08",
                ]
            ),
            "close": [10, 10.2, 10.4, 10.1, 10.5, 10.8],
        }
    )


def test_plot_kline_returns_fig_ax() -> None:
    fig, ax = plot_kline(_df())
    assert fig is not None
    assert ax is not None


def test_plot_stats_hist_returns_fig_ax() -> None:
    fig, ax = plot_stats_hist(_df(), column="close", bins=5)
    assert fig is not None
    assert ax is not None


def test_summarize_plot_input() -> None:
    out = summarize_plot_input(_df())
    assert "rows" in out
    assert "mean" in out


def test_plot_kline_missing_column() -> None:
    with pytest.raises(ValueError):
        plot_kline(pd.DataFrame({"date": ["2024-01-01"]}))
