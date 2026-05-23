"""Tests for csv_analyzer.stats."""

import math

import pandas as pd
import pytest

from csv_analyzer.stats import load_csv, summary_stats


# ── summary_stats ──────────────────────────────────────────────────────────────

class TestSummaryStats:

    def test_returns_dataframe(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_one_row_per_numeric_column(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df)
        # sample_df has 2 numeric columns: age, salary
        assert len(result) == 2
        assert set(result["column"]) == {"age", "salary"}

    def test_non_numeric_columns_excluded(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df)
        assert "name" not in result["column"].values
        assert "department" not in result["column"].values

    def test_mean_values(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df).set_index("column")
        assert result.loc["age", "mean"] == pytest.approx(35.0)
        assert result.loc["salary", "mean"] == pytest.approx(70_000.0)

    def test_median_values(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df).set_index("column")
        assert result.loc["age", "median"] == pytest.approx(35.0)
        assert result.loc["salary", "median"] == pytest.approx(70_000.0)

    def test_std_values(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df).set_index("column")
        expected_age_std = pd.Series([25, 30, 35, 40, 45], dtype=float).std()
        assert result.loc["age", "std"] == pytest.approx(expected_age_std)

    def test_min_max_values(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df).set_index("column")
        assert result.loc["age", "min"] == 25.0
        assert result.loc["age", "max"] == 45.0
        assert result.loc["salary", "min"] == 50_000.0
        assert result.loc["salary", "max"] == 90_000.0

    def test_statistic_columns_present(self, sample_df: pd.DataFrame) -> None:
        result = summary_stats(sample_df)
        for stat in ("mean", "median", "std", "min", "max"):
            assert stat in result.columns, f"Missing statistic column: {stat}"

    def test_raises_on_no_numeric_columns(self) -> None:
        df = pd.DataFrame({"colour": ["red", "blue"], "shape": ["circle", "square"]})
        with pytest.raises(ValueError, match="No numeric columns"):
            summary_stats(df)

    def test_single_row_std_is_nan(self) -> None:
        df = pd.DataFrame({"value": [42]})
        result = summary_stats(df).set_index("column")
        assert math.isnan(result.loc["value", "std"])


# ── load_csv ───────────────────────────────────────────────────────────────────

class TestLoadCsv:

    def test_loads_file(self, sample_csv) -> None:
        df = load_csv(sample_csv)
        assert len(df) == 5
        assert list(df.columns) == ["name", "department", "age", "salary"]

    def test_raises_on_missing_file(self, tmp_path) -> None:
        with pytest.raises(FileNotFoundError):
            load_csv(tmp_path / "nonexistent.csv")
