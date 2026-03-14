"""Signal generation services."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from lab.factor import compute_factor
from lab.feature import extract_features

from .base import Signal


REQUIRED_COLUMNS = {"close"}


def _validate_input(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


@dataclass
class ThresholdSignal(Signal):
    """Binary signal using a threshold on factor values."""

    threshold: float = 0.0

    def generate(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)
        fac = compute_factor(df)
        sig = (fac > self.threshold).astype(int)
        sig.name = "signal"
        return sig


@dataclass
class RuleSignal(Signal):
    """Rule-based signal combining factor and simple price feature."""

    factor_threshold: float = 0.0

    def generate(self, df: pd.DataFrame) -> pd.Series:
        _validate_input(df)

        fac = compute_factor(df)
        feat = extract_features(df)
        ma_dist = float(feat.get("ma_distance_5", 0.0))

        # If trend is weak, apply a stricter threshold.
        eff_threshold = self.factor_threshold + (0.01 if ma_dist < 0 else 0.0)

        sig = (fac > eff_threshold).astype(int)
        sig.name = "signal"
        return sig


def generate_signal(df: pd.DataFrame) -> pd.Series:
    """Spec-required default signal interface."""
    _validate_input(df)
    return ThresholdSignal(threshold=0.0).generate(df)


def generate_signal_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Optional helper returning signal plus key context columns."""
    _validate_input(df)
    out = df.copy()
    out["signal"] = generate_signal(df)
    return out


def summarize_signal(df: pd.DataFrame) -> dict[str, Any]:
    """Return quick summary of generated signals."""
    sig = generate_signal(df)
    value_counts = sig.value_counts(dropna=False).to_dict()
    return {
        "count": int(len(sig)),
        "active_ratio": float(sig.mean()) if len(sig) else 0.0,
        "distribution": {str(k): int(v) for k, v in value_counts.items()},
    }
