"""Plot utilities for lab outputs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

from lab.dataset import get_kline
from lab.pattern import run_big_move_pattern
from lab.stats import summary

from .base import Plotter


REQUIRED_KLINE_COLUMNS = {"date", "close"}


def _validate_kline(df: pd.DataFrame) -> None:
    missing = REQUIRED_KLINE_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


@dataclass
class MatplotlibPlotter(Plotter):
    """Default matplotlib plotter implementation."""

    figsize: tuple[float, float] = (10.0, 4.0)

    def plot_kline(self, df: pd.DataFrame):
        return plot_kline(df, figsize=self.figsize)


def plot_kline(df: pd.DataFrame, figsize: tuple[float, float] = (10.0, 4.0)):
    """Spec-required plotting interface."""
    _validate_kline(df)

    frame = df.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame = frame.sort_values("date")

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(frame["date"], frame["close"], linewidth=1.6, label="close")
    ax.set_title("KLine Close")
    ax.set_xlabel("date")
    ax.set_ylabel("close")
    ax.grid(alpha=0.25)
    ax.legend(loc="best")
    fig.autofmt_xdate()
    return fig, ax


def plot_stats_hist(df: pd.DataFrame, column: str = "close", bins: int = 20):
    """Plot histogram for one numeric column."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")

    fig, ax = plt.subplots(figsize=(8.0, 4.0))
    pd.to_numeric(df[column], errors="coerce").dropna().hist(ax=ax, bins=bins)
    ax.set_title(f"Distribution: {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("count")
    ax.grid(alpha=0.25)
    return fig, ax


def plot_kline_by_symbol(symbol: str, start: str, end: str):
    """Convenience helper: fetch kline via dataset and plot it."""
    df = get_kline(symbol=symbol, start=start, end=end)
    return plot_kline(df)


def plot_big_move_pattern(
    start: str,
    end: str,
    symbol: str | None = None,
    **params: Any,
):
    """Run pattern orchestration and visualize close distribution for events."""
    symbols = [symbol] if symbol else params.pop("symbols", None)
    result = run_big_move_pattern(start=start, end=end, symbols=symbols, **params)

    events = result.get("events", pd.DataFrame())
    if events.empty or "close" not in events.columns:
        fig, ax = plt.subplots(figsize=(8.0, 4.0))
        ax.set_title("BigMove Events (No Data)")
        ax.text(0.5, 0.5, "No events", ha="center", va="center", transform=ax.transAxes)
        ax.axis("off")
        return fig, ax, result

    fig, ax = plot_stats_hist(events, column="close")
    ax.set_title("BigMove Event Close Distribution")
    return fig, ax, result


def summarize_plot_input(df: pd.DataFrame) -> dict[str, Any]:
    """Small helper exposing summary before plotting."""
    _validate_kline(df)
    return summary(df[["close"]])
