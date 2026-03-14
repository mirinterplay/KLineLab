from __future__ import annotations

import pandas as pd
import pytest

from lab.factor import MomentumFactor, VolatilityFactor, compute_factor, compute_factor_meta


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
            ]),
            "close": [10, 10.2, 10.4, 10.1, 10.5, 10.8, 11.0],
        }
    )


def test_compute_factor_series() -> None:
    out = compute_factor(_df())
    assert isinstance(out, pd.Series)
    assert out.name == "factor"


def test_momentum_factor() -> None:
    out = MomentumFactor(window=3).compute(_df())
    assert isinstance(out, pd.Series)
    assert out.name == "momentum"


def test_volatility_factor() -> None:
    out = VolatilityFactor(window=3).compute(_df())
    assert isinstance(out, pd.Series)
    assert out.name == "volatility"


def test_compute_factor_meta() -> None:
    out = compute_factor_meta(_df())
    assert "features" in out
    assert "summary" in out


def test_missing_close_column() -> None:
    with pytest.raises(ValueError):
        compute_factor(pd.DataFrame({"open": [1, 2, 3]}))


def test_invalid_window() -> None:
    with pytest.raises(ValueError):
        MomentumFactor(window=0).compute(_df())
