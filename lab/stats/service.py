"""Statistics service functions (pure computation)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from .base import StatsAnalyzer

try:
    from sklearn.cluster import KMeans
except Exception:  # pragma: no cover
    KMeans = None


@dataclass
class SummaryAnalyzer(StatsAnalyzer):
    """Return summary metrics for numeric columns."""

    def run(self, df: pd.DataFrame) -> dict[str, Any]:
        return summary(df)


@dataclass
class FrequencyAnalyzer(StatsAnalyzer):
    """Return per-column value frequencies."""

    top_k: int = 10

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        return freq(df, top_k=self.top_k)


@dataclass
class CorrelationAnalyzer(StatsAnalyzer):
    """Return correlation matrix for numeric columns."""

    method: str = "pearson"

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        return corr(df, method=self.method)


@dataclass
class ClusterAnalyzer(StatsAnalyzer):
    """Cluster rows with KMeans using numeric features only."""

    n_clusters: int = 3
    random_state: int = 42

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        return cluster(df, n_clusters=self.n_clusters, random_state=self.random_state)


def _numeric_frame(df: pd.DataFrame) -> pd.DataFrame:
    num = df.select_dtypes(include=[np.number]).copy()
    if num.empty:
        raise ValueError("DataFrame has no numeric columns")
    return num


def summary(df: pd.DataFrame) -> dict[str, Any]:
    """Return summary stats for numeric columns."""
    num = _numeric_frame(df)
    desc = num.describe(percentiles=[0.25, 0.5, 0.75]).T

    out: dict[str, Any] = {
        "rows": int(len(df)),
        "numeric_columns": list(num.columns),
        "mean": desc["mean"].to_dict(),
        "std": desc["std"].fillna(0.0).to_dict(),
        "min": desc["min"].to_dict(),
        "p25": desc["25%"].to_dict(),
        "median": desc["50%"].to_dict(),
        "p75": desc["75%"].to_dict(),
        "max": desc["max"].to_dict(),
    }
    return out


def freq(df: pd.DataFrame, top_k: int = 10) -> pd.DataFrame:
    """Return top-k frequency table for each column."""
    if top_k <= 0:
        raise ValueError("top_k must be > 0")

    records: list[dict[str, Any]] = []
    for col in df.columns:
        vc = df[col].value_counts(dropna=False).head(top_k)
        for value, count in vc.items():
            records.append({"column": col, "value": value, "count": int(count)})
    return pd.DataFrame(records, columns=["column", "value", "count"])


def corr(df: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    """Return numeric correlation matrix."""
    if method not in {"pearson", "kendall", "spearman"}:
        raise ValueError("method must be one of: pearson, kendall, spearman")

    num = _numeric_frame(df)
    return num.corr(method=method)


def cluster(df: pd.DataFrame, n_clusters: int = 3, random_state: int = 42) -> pd.DataFrame:
    """Cluster numeric rows and return labels with inputs."""
    if n_clusters <= 0:
        raise ValueError("n_clusters must be > 0")
    if KMeans is None:
        raise ImportError("scikit-learn is required for cluster()")

    num = _numeric_frame(df).dropna(axis=0)
    if num.empty:
        raise ValueError("No valid numeric rows for clustering")
    if len(num) < n_clusters:
        raise ValueError("n_clusters cannot exceed number of valid rows")

    model = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    labels = model.fit_predict(num)

    out = num.copy()
    out["cluster"] = labels
    return out
