"""Regime module public API."""

from .base import RegimeDetector
from .service import (
    TrendRegime,
    VolatilityRegime,
    detect_regime,
    detect_regime_frame,
    summarize_regime,
)

__all__ = [
    "RegimeDetector",
    "VolatilityRegime",
    "TrendRegime",
    "detect_regime",
    "detect_regime_frame",
    "summarize_regime",
]
