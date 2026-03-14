"""Event module orchestration helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .base import Event
from .finder import BigMoveEvent, BreakoutEvent
from .stats import summary, to_frame


@dataclass
class EventEngine:
    """Run one or multiple event detectors over a frame."""

    detectors: list[Event]

    def run(self, df: pd.DataFrame) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for detector in self.detectors:
            out.extend(detector.detect(df))
        return out

    def run_frame(self, df: pd.DataFrame) -> pd.DataFrame:
        return to_frame(self.run(df))

    def run_summary(self, df: pd.DataFrame) -> dict[str, Any]:
        return summary(self.run(df))


def run_big_move(df: pd.DataFrame, window: int = 20, pct: float = 0.30) -> list[dict[str, Any]]:
    """Functional helper: run only BigMoveEvent."""
    engine = EventEngine(detectors=[BigMoveEvent(window=window, pct=pct)])
    return engine.run(df)


def run_breakout(df: pd.DataFrame, window: int = 20) -> list[dict[str, Any]]:
    """Functional helper: run only BreakoutEvent."""
    engine = EventEngine(detectors=[BreakoutEvent(window=window)])
    return engine.run(df)
