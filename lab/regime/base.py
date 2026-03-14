"""Base abstractions for regime module."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class RegimeDetector(ABC):
    """Abstract market-regime detector."""

    @abstractmethod
    def detect(self, df: pd.DataFrame) -> pd.Series:
        """Detect regime series from one DataFrame."""
        raise NotImplementedError
