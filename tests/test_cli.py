"""Integration tests for csv_analyzer.cli."""

import csv
from pathlib import Path

import pandas as pd
import pytest

from csv_analyzer.cli import run


class TestStatsCommand:

    def test_exits_zero(self, sample_csv) -> None:
        assert run(["stats", str(sample_csv)]) == 0

    def test_prints_stats_to_stdout(self, sample_csv, capsys) -> None:
        run(["stats", str(sample_csv)])
        out = capsys.readouterr().out
        assert "age" in out
        assert "salary" in out
        # all five stat names should appear in the output
        for stat in ("mean", "median", "std", "min", "max"):
            assert stat in out

    def test_writes_stats_csv(self, sample_csv, tmp_path) -> None:
        out_path = tmp_path / "stats.csv"
        code = run(["stats", str(sample_csv), "--output", str(out_path)])
        assert code == 0
        assert out_path.exists()
        df = pd.read_csv(out_path)
        assert "column" in df.columns
        assert set(df["column"]) == {"age", "salary"}

    def test_stats_csv_contains_correct_mean(self, sample_csv, tmp_path) -> None:
        out_path = tmp_path / "stats.csv"
        run(["stats", str(sample_csv), "--output", str(out_path)])
        df = pd.read_csv(out_path).set_index("column")
        assert df.loc["age", "mean"] == pytest.approx(35.0)
        assert df.loc["salary", "mean"] == pytest.approx(70_000.0)

    def test_missing_input_returns_1(self, tmp_path) -> None:
        code = run(["stats", str(tmp_path / "ghost.csv")])
        assert code == 1

    def test_no_numeric_returns_1(self, no_numeric_csv) -> None:
        code = run(["stats", no_numeric_csv])
        assert code == 1

    def test_missing_input_prints_error(self, tmp_path, capsys) -> None:
        run(["stats", str(tmp_path / "ghost.csv")])
        err = capsys.readouterr().err
        assert "Error" in err


class TestFilterCommand:

    def test_exits_zero(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        code = run(["filter", str(sample_csv), "age > 30", "--output", str(out)])
        assert code == 0

    def test_filtered_rows_correct(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        run(["filter", str(sample_csv), "age > 30", "--output", str(out)])
        df = pd.read_csv(out)
        assert len(df) == 3
        assert set(df["name"]) == {"Charlie", "Dave", "Eve"}

    def test_output_is_valid_csv(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        run(["filter", str(sample_csv), "salary >= 70000", "--output", str(out)])
        with open(out, newline="") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 3
        assert all(int(r["salary"]) >= 70_000 for r in rows)

    def test_filter_to_stdout(self, sample_csv, capsys) -> None:
        code = run(["filter", str(sample_csv), "age == 35"])
        assert code == 0
        out = capsys.readouterr().out
        assert "Charlie" in out

    def test_filter_empty_result_still_writes_header(
        self, sample_csv, tmp_path
    ) -> None:
        out = tmp_path / "out.csv"
        run(["filter", str(sample_csv), "age > 999", "--output", str(out)])
        df = pd.read_csv(out)
        assert len(df) == 0
        assert "age" in df.columns

    def test_invalid_condition_returns_1(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        code = run(["filter", str(sample_csv), "ghost_col > 5", "--output", str(out)])
        assert code == 1

    def test_invalid_condition_prints_error(self, sample_csv, tmp_path, capsys) -> None:
        out = tmp_path / "out.csv"
        run(["filter", str(sample_csv), "bad >>> syntax", "--output", str(out)])
        err = capsys.readouterr().err
        assert "Error" in err

    def test_missing_input_returns_1(self, tmp_path) -> None:
        out = tmp_path / "out.csv"
        code = run(["filter", str(tmp_path / "ghost.csv"), "age > 30", "--output", str(out)])
        assert code == 1

    def test_compound_filter(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        run(
            ["filter", str(sample_csv),
             "age > 30 and department == 'Eng'",
             "--output", str(out)],
        )
        df = pd.read_csv(out)
        assert set(df["name"]) == {"Charlie", "Eve"}

    def test_short_flag_output(self, sample_csv, tmp_path) -> None:
        out = tmp_path / "out.csv"
        code = run(["filter", str(sample_csv), "age < 30", "-o", str(out)])
        assert code == 0
        assert pd.read_csv(out)["name"].tolist() == ["Alice"]
