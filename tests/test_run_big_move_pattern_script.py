from __future__ import annotations

import pandas as pd

from scripts.run_big_move_pattern import before_to_days, load_symbols_file, run_study


def _panel() -> dict[str, pd.DataFrame]:
    df_a = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-08",
                    "2024-01-09",
                ]
            ),
            "close": [10.0, 10.2, 10.3, 10.5, 11.0, 12.0, 13.5],
        }
    )

    df_b = pd.DataFrame(
        {
            "date": pd.to_datetime(
                [
                    "2024-01-01",
                    "2024-01-02",
                    "2024-01-03",
                    "2024-01-04",
                    "2024-01-05",
                    "2024-01-08",
                    "2024-01-09",
                ]
            ),
            "close": [20.0, 20.1, 19.8, 19.9, 19.7, 19.5, 19.2],
        }
    )

    return {"000001": df_a, "000002": df_b}


def test_before_to_days() -> None:
    assert before_to_days(20) == 20


def test_load_symbols_file_txt(tmp_path) -> None:
    path = tmp_path / "symbols.txt"
    path.write_text("000001\n000002\n000001\n", encoding="utf-8")
    assert load_symbols_file(str(path)) == ["000001", "000002"]


def test_run_study_pipeline(monkeypatch) -> None:
    monkeypatch.setattr(
        "scripts.run_big_move_pattern.get_universe",
        lambda start, end, market: ["000001", "000002"],
    )
    monkeypatch.setattr(
        "scripts.run_big_move_pattern.get_panel",
        lambda symbols, start, end: _panel(),
    )

    out = run_study(
        start="2024-01-01",
        end="2024-01-31",
        window=5,
        pct=0.30,
        before=20,
        market="A",
        symbols=None,
        verbose=False,
    )

    assert out.meta["params"]["window"] == 5
    assert out.meta["params"]["pct"] == 0.30
    assert out.meta["params"]["lookback_days"] == 20

    assert isinstance(out.events, pd.DataFrame)
    assert isinstance(out.features, pd.DataFrame)

    assert "event_summary" in out.stats
    assert "feature_summary" in out.stats
    assert "feature_corr" in out.stats

    assert "rules" in out.pattern
    assert "metrics" in out.pattern

    diagnostics = out.meta.get("diagnostics", {})
    assert diagnostics.get("symbols_total") == 2
    assert diagnostics.get("panel_symbols") == 2
    assert diagnostics.get("panel_symbols_non_empty") == 2
    assert diagnostics.get("symbols_with_data") == 2
    assert diagnostics.get("events_detected_raw", 0) >= diagnostics.get("events_with_window", 0)
