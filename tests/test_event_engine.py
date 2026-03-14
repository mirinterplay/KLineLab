from __future__ import annotations

import pandas as pd
import pytest

from lab.event.engine import EventEngine


def _stub_loader(symbol: str, start: str, end: str) -> pd.DataFrame:
    _ = (symbol, start, end)
    return pd.DataFrame(
        [
            {"date": "2024-01-01", "close": 10},
            {"date": "2024-01-02", "close": 11},
            {"date": "2024-01-03", "close": 12},
            {"date": "2024-01-04", "close": 10},
            {"date": "2024-01-05", "close": 13},
        ]
    )


def test_find_big_move_events_basic() -> None:
    engine = EventEngine(kline_loader=_stub_loader)
    out = engine.find_big_move_events(
        symbol="000001",
        start="2024-01-01",
        end="2024-01-05",
        future_days=3,
        threshold=0.2,
    )

    assert "future_max_return" in out.columns
    assert "is_event" in out.columns
    assert bool(out.loc[0, "is_event"]) is True


def test_load_kline_with_injected_loader() -> None:
    engine = EventEngine(kline_loader=_stub_loader)
    df = engine.load_kline("000001", "2024-01-01", "2024-01-05")
    assert not df.empty
    assert list(df.columns)[:2] == ["date", "close"]


def test_future_max_return_invalid_window() -> None:
    engine = EventEngine(kline_loader=_stub_loader)
    with pytest.raises(ValueError):
        engine.find_big_move_events(
            symbol="000001",
            start="2024-01-01",
            end="2024-01-05",
            future_days=0,
            threshold=0.2,
        )
