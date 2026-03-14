from __future__ import annotations

import pandas as pd
import pytest

from lab.event import BigMoveEvent, BreakoutEvent, EventEngine, run_big_move, summary


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-08",
                ]
            ),
            "close": [10, 10.5, 11, 10.7, 12, 13],
        }
    )


def test_big_move_event_detect() -> None:
    events = BigMoveEvent(window=3, pct=0.1).detect(_sample_df())
    assert isinstance(events, list)
    assert all(e["event"] == "big_move" for e in events)


def test_breakout_event_detect() -> None:
    events = BreakoutEvent(window=3).detect(_sample_df())
    assert isinstance(events, list)
    assert all(e["event"] == "breakout" for e in events)


def test_event_engine_run_summary() -> None:
    engine = EventEngine(detectors=[BigMoveEvent(window=3, pct=0.1), BreakoutEvent(window=3)])
    out = engine.run_summary(_sample_df())
    assert "count" in out
    assert "by_event" in out


def test_run_big_move_helper() -> None:
    out = run_big_move(_sample_df(), window=3, pct=0.1)
    assert isinstance(out, list)


def test_missing_required_column() -> None:
    with pytest.raises(ValueError):
        BigMoveEvent().detect(pd.DataFrame({"date": ["2024-01-01"]}))


def test_summary_function() -> None:
    events = run_big_move(_sample_df(), window=3, pct=0.1)
    out = summary(events)
    assert "count" in out
