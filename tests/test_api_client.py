from __future__ import annotations

from typing import Any

import requests

from api.client import KLineAPIClient


class Resp:
    def __init__(self, status_code: int, payload: Any = None):
        self.status_code = status_code
        self._payload = [] if payload is None else payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(response=self)

    def json(self):
        return self._payload


class FakeRequests:
    def __init__(self):
        self.calls = []

    def get(self, url, params=None, headers=None, timeout=None):
        _ = (headers, timeout)
        self.calls.append((url, params))
        if params and "code" in params:
            return Resp(422)
        return Resp(200, [{"date": "2024-01-01", "close": 10.0}])


def test_get_kline_fallback_symbol_after_code_http_error(monkeypatch) -> None:
    fake = FakeRequests()
    monkeypatch.setattr("api.client.requests.get", fake.get)

    client = KLineAPIClient(base_url="http://stub")
    payload = client.get_kline(symbol="000001", start="2024-01-01", end="2024-01-31")

    assert isinstance(payload, list)
    assert len(fake.calls) == 2
    assert fake.calls[0][1].get("code") == "000001"
    assert fake.calls[1][1].get("symbol") == "000001"
