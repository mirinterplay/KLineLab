"""Factor computation services."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from lab.feature import extract_features
from lab.stats import summary

from .base import Factor


REQUIRED_COLUMNS = {"close"}


def _validate_input(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


@dataclass
class MomentumFactor(Factor):
    """Simple price momentum factor."""

    window: int = 20

    def compute(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)
        if self.window <= 0:
            raise ValueError("window must be > 0")

        close = pd.to_numeric(df["close"], errors="coerce")
        out = close.pct_change(self.window)
        out.name = "momentum"
        return out


@dataclass
class VolatilityFactor(Factor):
    """Risk factor based on rolling return volatility."""

    window: int = 20

    def compute(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)
        if self.window <= 0:
            raise ValueError("window must be > 0")

        close = pd.to_numeric(df["close"], errors="coerce")
        out = close.pct_change().rolling(self.window, min_periods=self.window).std(ddof=0)
        out.name = "volatility"
        return out


def compute_factor(df: pd.DataFrame) -> pd.Series:
    """Compute a default composite factor series.

    Spec-required interface:
    `compute_factor(df: pd.DataFrame) -> pd.Series`
    """
    _validate_input(df)

    mom = MomentumFactor(window=20).compute(df)
    vol = VolatilityFactor(window=20).compute(df)

    # Higher momentum and lower volatility are preferred.
    score = mom - vol
    score.name = "factor"
    return score


def compute_factor_meta(df: pd.DataFrame) -> dict[str, Any]:
    """Optional helper: provide snapshot features and summary for diagnostics."""
    _validate_input(df)
    return {
        "features": extract_features(df),
        "summary": summary(df[["close"]]),
    }
