"""Base definitions for dataset module."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol

import pandas as pd


class DatasetProvider(ABC):
    """Abstract provider for dataset loading/organization."""

    @abstractmethod
    def get_universe(self, start: str, end: str, market: str = "A") -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def get_kline(self, symbol: str, start: str, end: str, freq: str = "1d") -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def get_panel(self, symbols: list[str], start: str, end: str) -> dict[str, pd.DataFrame]:
        raise NotImplementedError

    @abstractmethod
    def get_window(self, df: pd.DataFrame, end_date: object, days: int) -> pd.DataFrame:
        raise NotImplementedError
