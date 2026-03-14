"""Pattern orchestrators.

Pattern is high-level and must not access API directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from lab.dataset import get_kline, get_panel, get_universe, get_window
from lab.event import BigMoveEvent, Event
from lab.feature import extract_batch
from lab.stats import summary

from .base import Pattern


@dataclass
class BigMovePattern(Pattern):
    """Orchestrate big-move pattern analysis over symbol universe."""

    event: Event | None = None

    def __post_init__(self) -> None:
        if self.event is None:
            self.event = BigMoveEvent(window=20, pct=0.30)

    def run(
        self,
        start: str,
        end: str,
        symbols: list[str] | None = None,
        **params: Any,
    ) -> dict[str, Any]:
        pct = float(params.get("pct", 0.30))
        window = int(params.get("window", 20))
        before = int(params.get("before", 20))

        event = BigMoveEvent(window=window, pct=pct)

        if symbols is None:
            market = str(params.get("market", "A"))
            symbols = get_universe(start=start, end=end, market=market)

        panel = get_panel(symbols=symbols, start=start, end=end)

        event_rows: list[dict[str, Any]] = []
        samples: list[pd.DataFrame] = []

        for symbol, df in panel.items():
            if df.empty:
                continue

            detections = event.detect(df)
            for item in detections:
                row = dict(item)
                row["symbol"] = symbol
                event_rows.append(row)

                window_df = get_window(df=df, end_date=item["date"], days=before)
                if not window_df.empty:
                    samples.append(window_df)

        events_df = pd.DataFrame(event_rows)
        features_df = extract_batch(samples) if samples else pd.DataFrame()

        event_summary = summary(events_df[["close"]]) if (not events_df.empty and "close" in events_df.columns) else {"rows": 0, "numeric_columns": [], "mean": {}, "std": {}, "min": {}, "p25": {}, "median": {}, "p75": {}, "max": {}}

        return {
            "events": events_df,
            "features": features_df,
            "event_summary": event_summary,
            "meta": {
                "start": start,
                "end": end,
                "symbols": symbols,
                "params": {"pct": pct, "window": window, "before": before},
            },
        }


def run_big_move_pattern(
    start: str,
    end: str,
    pct: float = 0.30,
    window: int = 20,
    before: int = 20,
    symbols: list[str] | None = None,
) -> dict[str, Any]:
    """Functional helper for big-move pattern research."""
    runner = BigMovePattern()
    return runner.run(
        start=start,
        end=end,
        symbols=symbols,
        pct=pct,
        window=window,
        before=before,
    )


def run_panel(
    symbols: list[str],
    start: str,
    end: str,
) -> dict[str, pd.DataFrame]:
    """Thin helper for pattern workflows requiring panel input."""
    return get_panel(symbols=symbols, start=start, end=end)


def run_single(
    symbol: str,
    start: str,
    end: str,
    detector: Event,
    before: int = 20,
) -> dict[str, Any]:
    """Run one event detector on one symbol and extract pre-event features."""
    df = get_kline(symbol=symbol, start=start, end=end)
    if df.empty:
        return {"events": pd.DataFrame(), "features": pd.DataFrame(), "event_summary": {"rows": 0}}

    events = detector.detect(df)
    events_df = pd.DataFrame(events)

    samples: list[pd.DataFrame] = []
    for item in events:
        window_df = get_window(df=df, end_date=item["date"], days=before)
        if not window_df.empty:
            samples.append(window_df)

    features_df = extract_batch(samples) if samples else pd.DataFrame()

    event_summary = summary(events_df[["close"]]) if (not events_df.empty and "close" in events_df.columns) else {"rows": 0, "numeric_columns": [], "mean": {}, "std": {}, "min": {}, "p25": {}, "median": {}, "p75": {}, "max": {}}

    return {
        "events": events_df,
        "features": features_df,
        "event_summary": event_summary,
    }
