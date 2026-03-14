"""Base abstractions for feature extraction."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Feature(ABC):
    """Abstract feature extractor."""

    @abstractmethod
    def extract(self, df: pd.DataFrame) -> dict[str, float]:
        """Extract features from one symbol/sample frame."""
        raise NotImplementedError
