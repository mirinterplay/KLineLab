"""KLineDB API client entry for KLineLab.

This module provides:
- `KLineAPIClient`: thin HTTP wrapper
- `get_api()`: singleton-style access point
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests

from api.cache import TTLCache
from config import settings


@dataclass
class KLineAPIClient:
    base_url: str
    token: str = ""
    timeout: float = 10.0
    cache: TTLCache | None = None

    def __post_init__(self) -> None:
        self.base_url = self.base_url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _build_url(self, path: str) -> str:
        path = path if path.startswith("/") else f"/{path}"
        return f"{self.base_url}{path}"

    def request(self, path: str, params: dict[str, Any] | None = None, use_cache: bool = True) -> Any:
        cache_key = f"{path}|{params}" if params else path
        if use_cache and self.cache is not None:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached

        resp = requests.get(
            self._build_url(path),
            params=params,
            headers=self._headers(),
            timeout=self.timeout,
        )
        resp.raise_for_status()
        payload = resp.json()

        if use_cache and self.cache is not None:
            self.cache.set(cache_key, payload)
        return payload

    def get_kline(self, symbol: str, start: str, end: str) -> Any:
        """Load kline with param-name fallback (`code` -> `symbol`)."""
        last_error: Exception | None = None
        for id_key in ("code", "symbol"):
            try:
                return self.request(
                    "/kline",
                    params={id_key: symbol, "start": start, "end": end},
                )
            except requests.HTTPError as exc:
                status_code = exc.response.status_code if exc.response is not None else None
                if status_code in {400, 404, 422}:
                    last_error = exc
                    continue
                raise
            except Exception as exc:
                last_error = exc
                continue

        if last_error is not None:
            raise last_error
        raise RuntimeError("Unexpected state in get_kline")


_api_client: KLineAPIClient | None = None


def get_api() -> KLineAPIClient:
    """Return a process-wide API client instance."""
    global _api_client
    if _api_client is None:
        _api_client = KLineAPIClient(
            base_url=settings.KLINE_DB_API_BASE_URL,
            token=settings.KLINE_DB_API_TOKEN,
            timeout=settings.KLINE_DB_API_TIMEOUT,
            cache=TTLCache(default_ttl=settings.KLINE_LAB_CACHE_TTL),
        )
    return _api_client
