"""Event statistics helpers (pure computation)."""

from __future__ import annotations

from typing import Any

import pandas as pd


REQUIRED_EVENT_COLUMNS = {"event", "date"}


def to_frame(events: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert event list to DataFrame with stable column order."""
    if not events:
        return pd.DataFrame(columns=["event", "date"])
    frame = pd.DataFrame(events)
    if "date" in frame.columns:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
        frame = frame.sort_values("date").reset_index(drop=True)
    return frame


def summary(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Return basic event summary statistics."""
    frame = to_frame(events)
    if frame.empty:
        return {"count": 0, "by_event": {}}

    missing = REQUIRED_EVENT_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    by_event = frame.groupby("event", dropna=False).size().to_dict()
    return {"count": int(len(frame)), "by_event": {str(k): int(v) for k, v in by_event.items()}}
