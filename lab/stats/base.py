"""Base abstractions for stats module."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class StatsAnalyzer(ABC):
    """Abstract analyzer for DataFrame statistical computation."""

    @abstractmethod
    def run(self, df: pd.DataFrame) -> Any:
        raise NotImplementedError
