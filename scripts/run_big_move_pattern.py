"""Run big-move event study and summarize pre-rise common patterns.

Pipeline (strict dependency order):
    dataset -> event -> dataset -> feature -> stats -> pattern

Usage example:
    python scripts/run_big_move_pattern.py \
        --start 2024-01-01 --end 2024-12-31 \
        --window 5 --pct 0.30 --before 20

Notes:
- `before` is direct trading-day lookback before each event date.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

if __package__ is None or __package__ == "":
    project_root = Path(__file__).resolve().parents[1]
    import sys
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from lab.dataset import get_panel, get_universe, get_window
from lab.event import BigMoveEvent
from lab.feature import extract_features
from lab.stats import corr, summary


EMPTY_SUMMARY: dict[str, Any] = {
    "rows": 0,
    "numeric_columns": [],
    "mean": {},
    "std": {},
    "min": {},
    "p25": {},
    "median": {},
    "p75": {},
    "max": {},
}


@dataclass
class BigMoveStudyResult:
    """Container of tabular outputs and aggregated statistics."""

    meta: dict[str, Any]
    events: pd.DataFrame
    features: pd.DataFrame
    stats: dict[str, Any]
    pattern: dict[str, Any]


def _log(enabled: bool, message: str) -> None:
    if enabled:
        print(f"[run_big_move_pattern] {message}", flush=True)


def before_to_days(before: int) -> int:
    """Normalize lookback days from CLI/runtime params."""
    if before <= 0:
        raise ValueError("before must be > 0")
    return before


def parse_symbols(raw: str | None) -> list[str] | None:
    """Parse comma-separated symbols into list."""
    if not raw:
        return None
    symbols = [item.strip() for item in raw.split(",") if item.strip()]
    return symbols or None


def load_symbols_file(path: str) -> list[str]:
    """Load symbols from txt/csv file (one symbol per line or first csv column)."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"symbols file not found: {path}")

    if file_path.suffix.lower() in {".csv"}:
        df = pd.read_csv(file_path)
        if df.empty:
            return []
        col_candidates = ["symbol", "ts_code", "code", "ticker"]
        col = next((c for c in col_candidates if c in df.columns), df.columns[0])
        values = [str(x).strip() for x in df[col].tolist() if str(x).strip()]
    else:
        values = [line.strip() for line in file_path.read_text(encoding="utf-8").splitlines() if line.strip()]

    out: list[str] = []
    seen: set[str] = set()
    for symbol in values:
        if symbol not in seen:
            seen.add(symbol)
            out.append(symbol)
    return out


def _safe_summary(df: pd.DataFrame) -> dict[str, Any]:
    if df.empty:
        return dict(EMPTY_SUMMARY)
    try:
        return summary(df)
    except ValueError:
        return dict(EMPTY_SUMMARY)


def _safe_corr(df: pd.DataFrame) -> dict[str, dict[str, float]]:
    if df.empty:
        return {}
    try:
        return corr(df).to_dict()
    except ValueError:
        return {}


def _infer_common_patterns(features_df: pd.DataFrame) -> dict[str, Any]:
    """Infer simple consensus rules from extracted pre-event features."""
    if features_df.empty:
        return {"rules": ["No valid pre-event samples."], "metrics": {"sample_count": 0}}

    ret_1d = pd.to_numeric(features_df.get("return_1d"), errors="coerce")
    ret_5d = pd.to_numeric(features_df.get("return_5d"), errors="coerce")
    vol_5 = pd.to_numeric(features_df.get("volatility_5"), errors="coerce")
    ma_dist_5 = pd.to_numeric(features_df.get("ma_distance_5"), errors="coerce")

    positive_1d_ratio = float((ret_1d > 0).mean()) if not ret_1d.dropna().empty else 0.0
    positive_5d_ratio = float((ret_5d > 0).mean()) if not ret_5d.dropna().empty else 0.0

    if not vol_5.dropna().empty:
        vol_median = float(vol_5.median())
        low_vol_ratio = float((vol_5 <= vol_median).mean())
    else:
        vol_median = float("nan")
        low_vol_ratio = 0.0

    if not ma_dist_5.dropna().empty:
        near_ma_ratio = float((ma_dist_5.abs() <= 0.03).mean())
    else:
        near_ma_ratio = 0.0

    rules: list[str] = []
    if positive_5d_ratio >= 0.6:
        rules.append("Most pre-event windows show positive 5-day drift.")
    if positive_1d_ratio >= 0.6:
        rules.append("Last day before trigger is frequently positive.")
    if low_vol_ratio >= 0.6:
        rules.append("Volatility tends to stay compressed before the move.")
    if near_ma_ratio >= 0.6:
        rules.append("Price tends to stay close to 5-day mean before breakout.")
    if not rules:
        rules.append("No strong consensus rule reached the configured thresholds.")

    return {
        "rules": rules,
        "metrics": {
            "sample_count": int(len(features_df)),
            "positive_1d_ratio": round(positive_1d_ratio, 4),
            "positive_5d_ratio": round(positive_5d_ratio, 4),
            "low_vol_ratio": round(low_vol_ratio, 4),
            "near_ma_ratio": round(near_ma_ratio, 4),
            "volatility_5_median": vol_median,
        },
    }


def run_study(
    start: str,
    end: str,
    window: int = 5,
    pct: float = 0.30,
    before: int = 20,
    market: str = "A",
    symbols: list[str] | None = None,
    verbose: bool = True,
    progress_step: int | None = None,
) -> BigMoveStudyResult:
    """Execute full event-study + pattern-statistics pipeline."""
    lookback_days = before_to_days(before)
    _log(
        verbose,
        f"start run: start={start} end={end} window={window} pct={pct} before={before} lookback_days={lookback_days}",
    )

    # dataset: load study universe and panel
    if symbols is None:
        _log(verbose, f"loading universe via dataset.get_universe(market={market})")
        symbols = get_universe(start=start, end=end, market=market)
        _log(verbose, f"universe loaded: symbols={len(symbols)}")
    else:
        _log(verbose, f"using provided symbols: symbols={len(symbols)}")

    if not symbols:
        _log(verbose, "universe is empty, downstream stages will have 0 rows")

    _log(verbose, "loading panel via dataset.get_panel(...) ...")
    panel = get_panel(symbols=symbols, start=start, end=end)

    panel_symbols = len(panel)
    panel_non_empty = sum(1 for df in panel.values() if not df.empty)
    panel_rows_total = int(sum(len(df) for df in panel.values()))
    _log(
        verbose,
        f"panel loaded: symbols={panel_symbols} non_empty={panel_non_empty} total_rows={panel_rows_total}",
    )

    # event: detect event dates for each symbol
    detector = BigMoveEvent(window=window, pct=pct)

    event_rows: list[dict[str, Any]] = []
    feature_rows: list[dict[str, Any]] = []

    diagnostics: dict[str, int] = {
        "symbols_total": len(symbols),
        "panel_symbols": panel_symbols,
        "panel_symbols_non_empty": panel_non_empty,
        "panel_rows_total": panel_rows_total,
        "symbols_scanned": 0,
        "symbols_empty": 0,
        "symbols_with_data": 0,
        "symbols_invalid_schema": 0,
        "symbols_hit_threshold": 0,
        "events_detected_raw": 0,
        "events_with_window": 0,
        "events_skipped_no_window": 0,
    }

    progress_every = progress_step if (progress_step is not None and progress_step > 0) else max(1, panel_symbols // 10)

    # dataset -> feature: pre-event window extraction + feature extraction
    for idx, (symbol, df) in enumerate(panel.items(), start=1):
        diagnostics["symbols_scanned"] = idx

        if df.empty:
            diagnostics["symbols_empty"] += 1
            continue

        diagnostics["symbols_with_data"] += 1

        if idx == 1:
            _log(verbose, f"sample columns for {symbol}: {list(df.columns)}")

        try:
            events = detector.detect(df)
        except ValueError as exc:
            diagnostics["symbols_invalid_schema"] += 1
            _log(verbose, f"skip {symbol}: {exc}; columns={list(df.columns)}")
            continue

        if events:
            diagnostics["symbols_hit_threshold"] += 1
        diagnostics["events_detected_raw"] += len(events)

        for item in events:
            event_date = item["date"]
            pre_window = get_window(df=df, end_date=event_date, days=lookback_days)
            if pre_window.empty:
                diagnostics["events_skipped_no_window"] += 1
                continue

            event_row = dict(item)
            event_row["symbol"] = symbol
            event_row["window_rows"] = int(len(pre_window))
            event_rows.append(event_row)

            feature_row: dict[str, Any] = {
                "symbol": symbol,
                "event_date": pd.to_datetime(event_date),
                "future_max_return": float(item.get("future_max_return", float("nan"))),
            }
            feature_row.update(extract_features(pre_window))
            feature_rows.append(feature_row)
            diagnostics["events_with_window"] += 1

        if idx % progress_every == 0:
            _log(
                verbose,
                (
                    f"progress {idx}/{panel_symbols}: symbols_with_data={diagnostics['symbols_with_data']} "
                    f"hit_symbols={diagnostics['symbols_hit_threshold']} raw_events={diagnostics['events_detected_raw']}"
                ),
            )

    _log(
        verbose,
        (
            "event scan done: "
            f"symbols_with_data={diagnostics['symbols_with_data']} "
            f"invalid_schema={diagnostics['symbols_invalid_schema']} "
            f"hit_symbols={diagnostics['symbols_hit_threshold']} "
            f"raw_events={diagnostics['events_detected_raw']} "
            f"usable_events={diagnostics['events_with_window']}"
        ),
    )

    events_df = pd.DataFrame(event_rows)
    if not events_df.empty and "date" in events_df.columns:
        events_df["date"] = pd.to_datetime(events_df["date"], errors="coerce")
        events_df = events_df.sort_values(["date", "symbol"]).reset_index(drop=True)

    features_df = pd.DataFrame(feature_rows)
    if not features_df.empty and "event_date" in features_df.columns:
        features_df["event_date"] = pd.to_datetime(features_df["event_date"], errors="coerce")
        features_df = features_df.sort_values(["event_date", "symbol"]).reset_index(drop=True)

    # stats: summarize detected events and extracted features
    if events_df.empty:
        event_stats = dict(EMPTY_SUMMARY)
    else:
        event_numeric = events_df.select_dtypes(include="number")
        event_stats = _safe_summary(event_numeric)

    if features_df.empty:
        feature_stats = dict(EMPTY_SUMMARY)
        feature_corr = {}
    else:
        feature_numeric = features_df.select_dtypes(include="number")
        feature_stats = _safe_summary(feature_numeric)
        feature_corr = _safe_corr(feature_numeric)

    # pattern: orchestrate the final common-pattern output
    pattern = _infer_common_patterns(features_df)

    _log(
        verbose,
        f"final rows: events={len(events_df)} samples={len(features_df)} pattern_rules={len(pattern.get('rules', []))}",
    )

    result = BigMoveStudyResult(
        meta={
            "start": start,
            "end": end,
            "market": market,
            "params": {
                "window": window,
                "pct": pct,
                "before": before,
                "lookback_days": lookback_days,
            },
            "symbol_count": len(symbols),
            "symbols": symbols,
            "diagnostics": diagnostics,
        },
        events=events_df,
        features=features_df,
        stats={
            "event_summary": event_stats,
            "feature_summary": feature_stats,
            "feature_corr": feature_corr,
        },
        pattern=pattern,
    )

    return result


def _json_default(value: Any) -> Any:
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"Unsupported JSON type: {type(value)}")


def dump_outputs(result: BigMoveStudyResult, output_dir: Path) -> dict[str, Path]:
    """Persist tables and summary payload to output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    events_path = output_dir / "events.csv"
    features_path = output_dir / "features.csv"
    summary_path = output_dir / "pattern.json"

    result.events.to_csv(events_path, index=False)
    result.features.to_csv(features_path, index=False)

    payload = {
        "meta": result.meta,
        "stats": result.stats,
        "pattern": result.pattern,
        "counts": {
            "events": int(len(result.events)),
            "samples": int(len(result.features)),
        },
    }

    summary_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default),
        encoding="utf-8",
    )

    return {
        "events_csv": events_path,
        "features_csv": features_path,
        "pattern_json": summary_path,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run big-move event study and pre-rise pattern stats.")
    parser.add_argument("--start", required=True, help="Start date, format: YYYY-MM-DD")
    parser.add_argument("--end", required=True, help="End date, format: YYYY-MM-DD")
    parser.add_argument("--window", type=int, default=5, help="Future window for event detection.")
    parser.add_argument("--pct", type=float, default=0.30, help="Event threshold for future max return.")
    parser.add_argument(
        "--before",
        type=int,
        default=20,
        help="Lookback days before event (trading-day rows).",
    )
    parser.add_argument("--market", default="A", help="Market code used when auto-loading universe.")
    parser.add_argument(
        "--symbols",
        default=None,
        help="Optional comma-separated symbols. If omitted, dataset.get_universe is used.",
    )
    parser.add_argument(
        "--symbols-file",
        default=None,
        help="Optional symbols file (.txt/.csv). Used if --symbols is not set.",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Optional output dir. Default: output/pattern/big_move_pattern_<timestamp>",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Disable intermediate progress logs.",
    )
    parser.add_argument(
        "--progress-step",
        type=int,
        default=None,
        help="Print progress every N symbols. Default is auto (about 10 checkpoints).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    symbols = parse_symbols(args.symbols)
    if symbols is None and args.symbols_file:
        symbols = load_symbols_file(args.symbols_file)
        print(f"[run_big_move_pattern] symbols loaded from file: {len(symbols)}")
    result = run_study(
        start=args.start,
        end=args.end,
        window=args.window,
        pct=args.pct,
        before=args.before,
        market=args.market,
        symbols=symbols,
        verbose=not args.quiet,
        progress_step=args.progress_step,
    )

    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path("output") / "pattern" / f"big_move_pattern_{stamp}"

    paths = dump_outputs(result=result, output_dir=output_dir)

    diagnostics = result.meta.get("diagnostics", {})
    print("[run_big_move_pattern] completed")
    print(f"events={len(result.events)} samples={len(result.features)}")
    print(f"window={args.window} pct={args.pct} before={args.before} lookback_days={before_to_days(args.before)}")
    print(
        "diagnostics: "
        f"symbols_total={diagnostics.get('symbols_total', 0)} "
        f"panel_non_empty={diagnostics.get('panel_symbols_non_empty', 0)} "
        f"invalid_schema={diagnostics.get('symbols_invalid_schema', 0)} "
        f"hit_symbols={diagnostics.get('symbols_hit_threshold', 0)} "
        f"raw_events={diagnostics.get('events_detected_raw', 0)} "
        f"usable_events={diagnostics.get('events_with_window', 0)}"
    )

    if diagnostics.get("symbols_total", 0) == 0:
        print("hint: universe is empty. check /universe endpoint or pass --symbols explicitly.")

    for key, path in paths.items():
        print(f"{key}: {path}")


if __name__ == "__main__":
    main()
