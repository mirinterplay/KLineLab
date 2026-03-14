from __future__ import annotations

import math

import pandas as pd
import pytest

from lab.utils import JsonLikeFormatter, chunked, ensure_datetime_column, safe_float, to_datetime


def test_to_datetime() -> None:
    ts = to_datetime("2024-01-01")
    assert str(ts.date()) == "2024-01-01"


def test_ensure_datetime_column() -> None:
    df = pd.DataFrame({"date": ["2024-01-01", "2024-01-02"]})
    out = ensure_datetime_column(df)
    assert str(out["date"].dtype).startswith("datetime64")


def test_chunked() -> None:
    out = chunked([1, 2, 3, 4, 5], size=2)
    assert out == [[1, 2], [3, 4], [5]]


def test_chunked_invalid_size() -> None:
    with pytest.raises(ValueError):
        chunked([1, 2], size=0)


def test_safe_float() -> None:
    assert safe_float("1.23") == 1.23
    assert math.isnan(safe_float("bad"))
    assert safe_float("bad", default=0.0) == 0.0


def test_formatter() -> None:
    fmt = JsonLikeFormatter(prefix="x")
    assert fmt.format({"a": 1}) == "x:{'a': 1}"
