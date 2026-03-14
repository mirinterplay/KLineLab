"""Signal module public API."""

from .base import Signal
from .service import (
    RuleSignal,
    ThresholdSignal,
    generate_signal,
    generate_signal_frame,
    summarize_signal,
)

__all__ = [
    "Signal",
    "ThresholdSignal",
    "RuleSignal",
    "generate_signal",
    "generate_signal_frame",
    "summarize_signal",
]
