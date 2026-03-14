from __future__ import annotations

import pandas as pd
import pytest

from lab.regime import TrendRegime, VolatilityRegime, detect_regime, summarize_regime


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


def test_detect_regime_series() -> None:
    out = detect_regime(_df())
    assert isinstance(out, pd.Series)
    assert out.name == "regime"


def test_volatility_regime() -> None:
    out = VolatilityRegime(window=5).detect(_df())
    assert isinstance(out, pd.Series)


def test_trend_regime() -> None:
    out = TrendRegime(window=5).detect(_df())
    assert isinstance(out, pd.Series)


def test_summarize_regime() -> None:
    out = summarize_regime(_df())
    assert "distribution" in out
    assert "close_summary" in out


def test_missing_close_column() -> None:
    with pytest.raises(ValueError):
        detect_regime(pd.DataFrame({"open": [1, 2, 3]}))


def test_invalid_window() -> None:
    with pytest.raises(ValueError):
        VolatilityRegime(window=1).detect(_df())
