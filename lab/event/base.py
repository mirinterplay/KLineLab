"""Base abstractions for event detection."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class Event(ABC):
    """Abstract event detector."""

    @abstractmethod
    def detect(self, df: pd.DataFrame) -> list[dict[str, Any]]:
        """Detect events from one symbol DataFrame."""
        raise NotImplementedError
