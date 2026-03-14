"""Dataset service functions.

This module is the only lab layer that can access `api.client`.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from api.client import KLineAPIClient, get_api


SYMBOL_KEYS = ("symbol", "ts_code", "code", "ticker", "stock_code", "sec_code")
DATE_KEYS = ("date", "trade_date", "datetime", "time", "timestamp", "ts", "dt")
CLOSE_KEYS = ("close", "close_price", "closePrice", "adj_close", "adjClose", "c")


def _extract_symbols(payload: Any) -> list[str]:
    """Extract symbol list from different API payload shapes."""
    data = payload

    if isinstance(data, dict):
        for key in ("symbols", "data", "items", "result", "rows", "list"):
            if key in data:
                data = data[key]
                break

    if not isinstance(data, list):
        return []

    out: list[str] = []
    seen: set[str] = set()
    for item in data:
        symbol: str | None = None
        if isinstance(item, dict):
            for key in SYMBOL_KEYS:
                value = item.get(key)
                if value is not None and str(value).strip():
                    symbol = str(value).strip()
                    break
        elif item is not None:
            symbol = str(item).strip()

        if symbol and symbol not in seen:
            seen.add(symbol)
            out.append(symbol)
    return out


def _normalize_rows(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, dict):
        if "data" in payload:
            payload = payload["data"]
        elif "items" in payload:
            payload = payload["items"]

    if not isinstance(payload, list):
        raise ValueError("Unexpected payload format; expected list-like records")
    return payload


def _find_column(columns: list[str], candidates: tuple[str, ...]) -> str | None:
    lower_to_raw = {col.lower(): col for col in columns}
    for key in candidates:
        if key.lower() in lower_to_raw:
            return lower_to_raw[key.lower()]
    return None


def _to_datetime_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        vals = pd.to_numeric(series, errors="coerce")
        clean = vals.dropna()
        # Treat 8-digit integer dates like 20250102 as YYYYMMDD.
        if not clean.empty and (clean.between(19000101, 21001231)).all():
            return pd.to_datetime(vals.astype("Int64").astype(str), format="%Y%m%d", errors="coerce")
    return pd.to_datetime(series, errors="coerce")


def _normalize_kline_columns(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    work = df.copy()
    cols = list(work.columns)

    date_col = _find_column(cols, DATE_KEYS)
    close_col = _find_column(cols, CLOSE_KEYS)

    rename_map: dict[str, str] = {}
    if date_col and date_col != "date":
        rename_map[date_col] = "date"
    if close_col and close_col != "close":
        rename_map[close_col] = "close"
    if rename_map:
        work = work.rename(columns=rename_map)

    if "date" not in work.columns and isinstance(work.index, pd.DatetimeIndex):
        work = work.reset_index().rename(columns={work.reset_index().columns[0]: "date"})

    if "date" in work.columns:
        work["date"] = _to_datetime_series(work["date"])

    if "close" in work.columns:
        work["close"] = pd.to_numeric(work["close"], errors="coerce")

    return work


def _to_frame(rows: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    df = _normalize_kline_columns(df)
    if not df.empty and "date" in df.columns:
        df = df.sort_values("date").reset_index(drop=True)
    return df


def get_universe(start: str, end: str, market: str = "A", api: KLineAPIClient | None = None) -> list[str]:
    """Return symbols for the given date range and market.

    Falls back to empty list if API endpoint is not implemented yet.
    """
    client = get_api() if api is None else api

    # Prefer dedicated endpoint; keep behavior stable on failures.
    if hasattr(client, "request"):
        for path in ("/universe", "/symbols", "/stocks"):
            try:
                payload = client.request(
                    path,
                    params={"start": start, "end": end, "market": market},
                )
                symbols = _extract_symbols(payload)
                if symbols:
                    return symbols
            except Exception:
                continue

    return []


def get_kline(
    symbol: str,
    start: str,
    end: str,
    freq: str = "1d",
    api: KLineAPIClient | None = None,
) -> pd.DataFrame:
    """Load kline for one symbol."""
    client = get_api() if api is None else api

    # First try dedicated method.
    if hasattr(client, "get_kline"):
        payload = client.get_kline(symbol=symbol, start=start, end=end)
    else:
        # Generic fallback with param-name compatibility (`code` -> `symbol`).
        payload = None
        last_error: Exception | None = None

        base_params: dict[str, Any] = {"start": start, "end": end}
        if freq != "1d":
            base_params["freq"] = freq

        for id_key in ("code", "symbol"):
            try:
                params = dict(base_params)
                params[id_key] = symbol
                payload = client.request("/kline", params=params)
                break
            except Exception as exc:
                last_error = exc

        if payload is None:
            if last_error is not None:
                raise last_error
            raise RuntimeError("Unexpected state while requesting kline")

    rows = _normalize_rows(payload)
    return _to_frame(rows)


def get_panel(
    symbols: list[str],
    start: str,
    end: str,
    api: KLineAPIClient | None = None,
) -> dict[str, pd.DataFrame]:
    """Load multiple symbols into a symbol->DataFrame map."""
    panel: dict[str, pd.DataFrame] = {}
    for symbol in symbols:
        panel[symbol] = get_kline(symbol=symbol, start=start, end=end, api=api)
    return panel


def get_window(df: pd.DataFrame, end_date: object, days: int) -> pd.DataFrame:
    """Slice trailing `days` rows up to and including `end_date`."""
    if days <= 0:
        raise ValueError("days must be > 0")
    if df.empty:
        return df.copy()
    if "date" not in df.columns:
        raise ValueError("DataFrame must contain `date` column")

    date_value = pd.to_datetime(end_date)
    work = df.copy()
    work["date"] = pd.to_datetime(work["date"], errors="coerce")
    work = work[work["date"] <= date_value].sort_values("date")
    if work.empty:
        return work.reset_index(drop=True)
    return work.tail(days).reset_index(drop=True)
