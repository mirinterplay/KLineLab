"""Base abstractions for plot module."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Plotter(ABC):
    """Abstract plotter interface."""

    @abstractmethod
    def plot_kline(self, df: pd.DataFrame):
        """Render kline/candlestick-like plot from DataFrame."""
        raise NotImplementedError
