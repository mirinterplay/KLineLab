"""Window helpers for event detection."""

from __future__ import annotations

import pandas as pd


def future_max_return(close: pd.Series, window: int) -> pd.Series:
    """Compute forward max return in `window` days (inclusive)."""
    if window <= 0:
        raise ValueError("window must be > 0")

    close = close.astype(float)
    forward_max = close[::-1].rolling(window=window, min_periods=1).max()[::-1]
    return (forward_max / close) - 1.0


def breakout_flag(close: pd.Series, window: int) -> pd.Series:
    """Flag rows where close breaks above prior rolling high."""
    if window <= 1:
        raise ValueError("window must be > 1")

    close = close.astype(float)
    rolling_high = close.shift(1).rolling(window=window - 1, min_periods=window - 1).max()
    return (close > rolling_high).fillna(False)
