from __future__ import annotations

import pandas as pd

from lab.event import BigMoveEvent
from lab.pattern import BigMovePattern, run_single


def test_run_single_smoke(monkeypatch) -> None:
    def fake_get_kline(symbol: str, start: str, end: str, freq: str = "1d") -> pd.DataFrame:
        _ = (symbol, start, end, freq)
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

    monkeypatch.setattr("lab.pattern.service.get_kline", fake_get_kline)

    out = run_single(
        symbol="000001",
        start="2024-01-01",
        end="2024-01-08",
        detector=BigMoveEvent(window=3, pct=0.1),
        before=3,
    )

    assert "events" in out
    assert "features" in out
    assert "event_summary" in out


def test_big_move_pattern_run_with_symbols(monkeypatch) -> None:
    def fake_get_panel(symbols: list[str], start: str, end: str):
        _ = (start, end)
        frame = pd.DataFrame(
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
        return {s: frame.copy() for s in symbols}

    monkeypatch.setattr("lab.pattern.service.get_panel", fake_get_panel)

    runner = BigMovePattern()
    out = runner.run(
        start="2024-01-01",
        end="2024-01-08",
        symbols=["000001", "000002"],
        pct=0.1,
        window=3,
        before=3,
    )

    assert "events" in out
    assert "features" in out
    assert "meta" in out
