"""Base abstractions for factor module."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Factor(ABC):
    """Abstract factor calculator."""

    @abstractmethod
    def compute(self, df: pd.DataFrame) -> pd.Series:
        """Compute factor series from one symbol DataFrame."""
        raise NotImplementedError
