from __future__ import annotations

import pandas as pd
import pytest

from api.client import KLineAPIClient
from lab.dataset import get_kline, get_panel, get_universe, get_window


class StubAPI(KLineAPIClient):
    def __init__(self) -> None:
        super().__init__(base_url="http://stub")

    def request(self, path, params=None, use_cache=True):
        if path == "/universe":
            return {"symbols": ["000001", "000002"]}
        if path == "/kline":
            return [
                {"date": "2024-01-01", "close": 10.0},
                {"date": "2024-01-02", "close": 11.0},
            ]
        return []

    def get_kline(self, symbol: str, start: str, end: str):
        return {"data": self.request("/kline")}


class TradeDateStubAPI(StubAPI):
    def get_kline(self, symbol: str, start: str, end: str):
        _ = (symbol, start, end)
        return {
            "data": [
                {"trade_date": "20240101", "close": 10.0},
                {"trade_date": "20240102", "close": 11.0},
            ]
        }


class SymbolFallbackStubAPI(StubAPI):
    def request(self, path, params=None, use_cache=True):
        if path == "/universe":
            raise RuntimeError("endpoint missing")
        if path == "/symbols":
            return {"data": [{"ts_code": "000001"}, {"ts_code": "000002"}]}
        return super().request(path, params=params, use_cache=use_cache)


class KlineCodeOnlyStubAPI(StubAPI):
    def get_kline(self, symbol: str, start: str, end: str):
        if symbol and start and end:
            return {"data": [{"date": "2024-01-01", "close": 10.0}]}
        return {"data": []}


class GenericCodeOnlyStubAPI(KLineAPIClient):
    def __init__(self) -> None:
        super().__init__(base_url="http://stub")

    def request(self, path, params=None, use_cache=True):
        if path == "/kline":
            if params and "code" in params:
                return [{"date": "2024-01-01", "close": 10.0}]
            raise RuntimeError("code parameter required")
        return []


class BrokenUniverseStub(StubAPI):
    def request(self, path, params=None, use_cache=True):
        raise RuntimeError("endpoint missing")


def test_get_universe_success() -> None:
    out = get_universe("2024-01-01", "2024-01-31", api=StubAPI())
    assert out == ["000001", "000002"]


def test_get_universe_fallback_symbols_endpoint() -> None:
    out = get_universe("2024-01-01", "2024-01-31", api=SymbolFallbackStubAPI())
    assert out == ["000001", "000002"]


def test_get_universe_fallback_empty() -> None:
    out = get_universe("2024-01-01", "2024-01-31", api=BrokenUniverseStub())
    assert out == []


def test_get_kline_returns_dataframe() -> None:
    df = get_kline("000001", "2024-01-01", "2024-01-31", api=StubAPI())
    assert isinstance(df, pd.DataFrame)
    assert list(df.columns) == ["date", "close"]


def test_get_kline_renames_trade_date() -> None:
    df = get_kline("000001", "2024-01-01", "2024-01-31", api=TradeDateStubAPI())
    assert "date" in df.columns
    assert "close" in df.columns
    assert str(df.iloc[0]["date"].date()) == "2024-01-01"


def test_get_kline_supports_code_param_client_method() -> None:
    df = get_kline("000001", "2024-01-01", "2024-01-31", api=KlineCodeOnlyStubAPI())
    assert not df.empty


def test_get_kline_generic_request_supports_code_param() -> None:
    df = get_kline("000001", "2024-01-01", "2024-01-31", api=GenericCodeOnlyStubAPI())
    assert not df.empty


def test_get_panel_returns_mapping() -> None:
    panel = get_panel(["000001", "000002"], "2024-01-01", "2024-01-31", api=StubAPI())
    assert set(panel.keys()) == {"000001", "000002"}
    assert all(isinstance(v, pd.DataFrame) for v in panel.values())


def test_get_window_happy_path() -> None:
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"]),
            "close": [10, 11, 12, 13],
        }
    )
    out = get_window(df, end_date="2024-01-03", days=2)
    assert len(out) == 2
    assert str(out.iloc[-1]["date"].date()) == "2024-01-03"


def test_get_window_invalid_days() -> None:
    with pytest.raises(ValueError):
        get_window(pd.DataFrame({"date": [], "close": []}), end_date="2024-01-01", days=0)


def test_get_window_requires_date_column() -> None:
    with pytest.raises(ValueError):
        get_window(pd.DataFrame({"close": [1, 2, 3]}), end_date="2024-01-01", days=2)
