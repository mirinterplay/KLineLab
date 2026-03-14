"""Base abstractions for signal module."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Signal(ABC):
    """Abstract trading signal generator."""

    @abstractmethod
    def generate(self, df: pd.DataFrame) -> pd.Series:
        """Generate signal series from one DataFrame."""
        raise NotImplementedError
