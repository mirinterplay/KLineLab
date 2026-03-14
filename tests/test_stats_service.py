from __future__ import annotations

import pandas as pd
import pytest

from lab.stats import cluster, corr, freq, summary


def _df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "close": [10, 11, 11, 12, 13, 13],
            "volume": [100, 110, 120, 130, 140, 150],
            "sector": ["A", "A", "B", "B", "C", "C"],
        }
    )


def test_summary_basic() -> None:
    out = summary(_df())
    assert out["rows"] == 6
    assert "close" in out["mean"]


def test_freq_basic() -> None:
    out = freq(_df(), top_k=2)
    assert isinstance(out, pd.DataFrame)
    assert set(out.columns) == {"column", "value", "count"}


def test_corr_basic() -> None:
    out = corr(_df())
    assert isinstance(out, pd.DataFrame)
    assert "close" in out.columns


def test_corr_invalid_method() -> None:
    with pytest.raises(ValueError):
        corr(_df(), method="invalid")


def test_freq_invalid_top_k() -> None:
    with pytest.raises(ValueError):
        freq(_df(), top_k=0)


def test_cluster_invalid_n_clusters() -> None:
    with pytest.raises(ValueError):
        cluster(_df(), n_clusters=0)
