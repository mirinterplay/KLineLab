from __future__ import annotations

import pandas as pd
import pytest

from lab.signal import RuleSignal, ThresholdSignal, generate_signal, summarize_signal


def _df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime([
                "2024-01-01",
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
                "2024-01-05",
                "2024-01-08",
                "2024-01-09",
                "2024-01-10",
                "2024-01-11",
                "2024-01-12",
                "2024-01-15",
                "2024-01-16",
                "2024-01-17",
                "2024-01-18",
                "2024-01-19",
                "2024-01-22",
                "2024-01-23",
                "2024-01-24",
                "2024-01-25",
                "2024-01-26",
                "2024-01-29",
                "2024-01-30",
            ]),
            "close": [10, 10.2, 10.4, 10.1, 10.5, 10.8, 11.0, 10.9, 11.1, 11.2, 11.3, 11.5, 11.4, 11.6, 11.7, 11.8, 12.0, 11.9, 12.1, 12.2, 12.3, 12.4],
        }
    )


def test_generate_signal_series() -> None:
    out = generate_signal(_df())
    assert isinstance(out, pd.Series)
    assert out.name == "signal"


def test_threshold_signal() -> None:
    out = ThresholdSignal(threshold=0.01).generate(_df())
    assert isinstance(out, pd.Series)


def test_rule_signal() -> None:
    out = RuleSignal(factor_threshold=0.0).generate(_df())
    assert isinstance(out, pd.Series)


def test_summarize_signal() -> None:
    out = summarize_signal(_df())
    assert "count" in out
    assert "distribution" in out


def test_missing_close_column() -> None:
    with pytest.raises(ValueError):
        generate_signal(pd.DataFrame({"open": [1, 2, 3]}))
