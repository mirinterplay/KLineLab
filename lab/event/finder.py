"""Concrete event detectors."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .base import Event
from .window import breakout_flag, future_max_return


REQUIRED_COLUMNS = {"date", "close"}


def _validate_frame(df: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


@dataclass
class BigMoveEvent(Event):
    """Detect rows whose forward max return reaches threshold."""

    window: int = 20
    pct: float = 0.30

    def detect(self, df: pd.DataFrame) -> list[dict[str, Any]]:
        _validate_frame(df)
        frame = df.copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
        frame = frame.sort_values("date").reset_index(drop=True)

        future_ret = future_max_return(frame["close"], window=self.window)
        hits = frame[future_ret >= self.pct]

        events: list[dict[str, Any]] = []
        for idx in hits.index:
            events.append(
                {
                    "event": "big_move",
                    "date": frame.loc[idx, "date"],
                    "close": float(frame.loc[idx, "close"]),
                    "future_max_return": float(future_ret.loc[idx]),
                }
            )
        return events


@dataclass
class BreakoutEvent(Event):
    """Detect rows where price breaks previous highs."""

    window: int = 20

    def detect(self, df: pd.DataFrame) -> list[dict[str, Any]]:
        _validate_frame(df)
        frame = df.copy()
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
        frame = frame.sort_values("date").reset_index(drop=True)

        hits = breakout_flag(frame["close"], window=self.window)
        out = frame[hits]

        events: list[dict[str, Any]] = []
        for idx in out.index:
            events.append(
                {
                    "event": "breakout",
                    "date": frame.loc[idx, "date"],
                    "close": float(frame.loc[idx, "close"]),
                }
            )
        return events
