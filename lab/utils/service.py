"""Common utility functions shared across lab modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import math
import pandas as pd

from .base import Formatter


@dataclass
class JsonLikeFormatter(Formatter):
    """Simple formatter producing stable string output."""

    prefix: str = "utils"

    def format(self, payload: Any) -> str:
        return f"{self.prefix}:{payload}"


def to_datetime(value: object) -> pd.Timestamp:
    """Convert value to pandas Timestamp."""
    return pd.to_datetime(value)


def ensure_datetime_column(df: pd.DataFrame, column: str = "date") -> pd.DataFrame:
    """Return a copy with `column` converted to datetime."""
    if column not in df.columns:
        raise ValueError(f"Column not found: {column}")
    out = df.copy()
    out[column] = pd.to_datetime(out[column], errors="coerce")
    return out


def chunked(items: list[Any], size: int) -> list[list[Any]]:
    """Split list into fixed-size chunks."""
    if size <= 0:
        raise ValueError("size must be > 0")
    return [items[i : i + size] for i in range(0, len(items), size)]


def safe_float(value: object, default: float = float("nan")) -> float:
    """Best-effort float conversion with fallback default."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return default
    if math.isnan(num) and not math.isnan(default):
        return default
    return num
