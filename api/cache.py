"""Simple in-memory TTL cache for API responses."""

from __future__ import annotations

import time
from threading import Lock
from typing import Any


class TTLCache:
    """Thread-safe minimal TTL cache."""

    def __init__(self, default_ttl: int = 60) -> None:
        self.default_ttl = default_ttl
        self._lock = Lock()
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        now = time.time()
        with self._lock:
            value = self._store.get(key)
            if value is None:
                return None
            expires_at, payload = value
            if expires_at < now:
                self._store.pop(key, None)
                return None
            return payload

    def set(self, key: str, payload: Any, ttl: int | None = None) -> None:
        effective_ttl = self.default_ttl if ttl is None else ttl
        expires_at = time.time() + max(0, effective_ttl)
        with self._lock:
            self._store[key] = (expires_at, payload)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
