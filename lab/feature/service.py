"""Feature extraction service functions.

This module performs pure computation and does not request data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .base import Feature


REQUIRED_COLUMNS = {"close"}


class BasicFeature(Feature):
    """Minimal feature extractor implementation for skeleton usage."""

    def extract(self, df: pd.DataFrame) -> dict[str, float]:
        _validate_input(df)

        close = pd.to_numeric(df["close"], errors="coerce").dropna()
        if close.empty:
            return {
                "return_1d": np.nan,
                "return_5d": np.nan,
                "volatility_5": np.nan,
                "ma_distance_5": np.nan,
            }

        ret_1d = close.pct_change(1).iloc[-1] if len(close) >= 2 else np.nan
        ret_5d = close.pct_change(5).iloc[-1] if len(close) >= 6 else np.nan
        vol_5 = close.pct_change().tail(5).std(ddof=0) if len(close) >= 6 else np.nan

        ma_5 = close.tail(5).mean() if len(close) >= 5 else close.mean()
        ma_dist_5 = (close.iloc[-1] / ma_5 - 1.0) if ma_5 and not np.isnan(ma_5) else np.nan

        return {
            "return_1d": _to_float(ret_1d),
            "return_5d": _to_float(ret_5d),
            "volatility_5": _to_float(vol_5),
            "ma_distance_5": _to_float(ma_dist_5),
        }


def _to_float(value: float | np.floating | None) -> float:
    return float(value) if value is not None else np.nan


def _validate_input(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def extract_features(df: pd.DataFrame) -> dict[str, float]:
    """Extract feature dict from one DataFrame sample."""
    extractor = BasicFeature()
    return extractor.extract(df)


def extract_batch(samples: list[pd.DataFrame]) -> pd.DataFrame:
    """Extract features for a batch of samples and return tabular output."""
    rows: list[dict[str, float]] = []
    for df in samples:
        rows.append(extract_features(df))
    return pd.DataFrame(rows)
