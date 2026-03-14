"""Base abstractions for utils module."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Formatter(ABC):
    """Abstract formatter for common utility output."""

    @abstractmethod
    def format(self, payload: Any) -> str:
        raise NotImplementedError
