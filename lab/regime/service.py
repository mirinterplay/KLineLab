"""Market regime detection services."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from lab.feature import extract_features
from lab.stats import summary

from .base import RegimeDetector


REQUIRED_COLUMNS = {"close"}


def _validate_input(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


@dataclass
class VolatilityRegime(RegimeDetector):
    """Regime by rolling volatility quantile split."""

    window: int = 20

    def detect(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)
        if self.window <= 1:
            raise ValueError("window must be > 1")

        close = pd.to_numeric(df["close"], errors="coerce")
        vol = close.pct_change().rolling(self.window, min_periods=self.window).std(ddof=0)

        # high_vol / low_vol split by median of available volatility.
        med = vol.dropna().median() if not vol.dropna().empty else np.nan
        regime = pd.Series(index=df.index, dtype="object")
        if np.isnan(med):
            regime[:] = "unknown"
        else:
            regime[:] = np.where(vol >= med, "high_vol", "low_vol")
            regime[vol.isna()] = "unknown"

        regime.name = "regime"
        return regime


@dataclass
class TrendRegime(RegimeDetector):
    """Regime by MA distance sign."""

    window: int = 20

    def detect(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)
        if self.window <= 1:
            raise ValueError("window must be > 1")

        close = pd.to_numeric(df["close"], errors="coerce")
        ma = close.rolling(self.window, min_periods=self.window).mean()

        regime = pd.Series(index=df.index, dtype="object")
        regime[:] = np.where(close >= ma, "up_trend", "down_trend")
        regime[ma.isna()] = "unknown"
        regime.name = "regime"
        return regime


def detect_regime(df: pd.DataFrame) -> pd.Series:
    """Spec-required default regime interface."""
    _validate_input(df)
    return VolatilityRegime(window=20).detect(df)


def detect_regime_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Optional helper returning dataframe with regime column."""
    _validate_input(df)
    out = df.copy()
    out["regime"] = detect_regime(df)
    return out


def summarize_regime(df: pd.DataFrame) -> dict[str, Any]:
    """Return regime distribution and base close summary."""
    _validate_input(df)
    regime = detect_regime(df)
    dist = regime.value_counts(dropna=False).to_dict()
    return {
        "distribution": {str(k): int(v) for k, v in dist.items()},
        "close_summary": summary(df[["close"]]),
        "feature_snapshot": extract_features(df),
    }
