from __future__ import annotations

import pandas as pd
import pytest

from lab.feature import BasicFeature, extract_batch, extract_features


def test_extract_features_basic() -> None:
    df = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-08",
                ]
            ),
            "close": [10, 11, 12, 11, 12, 13],
        }
    )

    out = extract_features(df)
    assert set(out.keys()) == {"return_1d", "return_5d", "volatility_5", "ma_distance_5"}


def test_extract_batch() -> None:
    df1 = pd.DataFrame({"close": [10, 11, 12, 13, 14, 15]})
    df2 = pd.DataFrame({"close": [20, 20, 19, 18, 18, 19]})
    out = extract_batch([df1, df2])

    assert isinstance(out, pd.DataFrame)
    assert len(out) == 2
    assert "return_1d" in out.columns


def test_missing_close_column() -> None:
    extractor = BasicFeature()
    with pytest.raises(ValueError):
        extractor.extract(pd.DataFrame({"open": [1, 2, 3]}))
