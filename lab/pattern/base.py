"""Base abstractions for pattern module."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Pattern(ABC):
    """High-level pattern orchestrator interface."""

    @abstractmethod
    def run(
        self,
        start: str,
        end: str,
        symbols: list[str] | None = None,
        **params: Any,
    ) -> Any:
        raise NotImplementedError
