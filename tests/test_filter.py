"""Tests for csv_analyzer.filter."""

import pandas as pd
import pytest

from csv_analyzer.filter import filter_rows


class TestFilterRows:

    def test_numeric_greater_than(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age > 30")
        assert list(result["age"]) == [35, 40, 45]

    def test_numeric_less_than_or_equal(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "salary <= 60000")
        assert set(result["name"]) == {"Alice", "Bob"}

    def test_string_equality(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "department == 'Eng'")
        assert set(result["name"]) == {"Alice", "Charlie", "Eve"}

    def test_compound_and_condition(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age > 30 and salary < 90000")
        assert set(result["name"]) == {"Charlie", "Dave"}

    def test_compound_or_condition(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age < 27 or age > 43")
        assert set(result["name"]) == {"Alice", "Eve"}

    def test_empty_result(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age > 100")
        assert len(result) == 0
        assert list(result.columns) == list(sample_df.columns)

    def test_all_rows_match(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age >= 0")
        assert len(result) == len(sample_df)

    def test_result_index_reset(self, sample_df: pd.DataFrame) -> None:
        result = filter_rows(sample_df, "age > 30")
        assert list(result.index) == list(range(len(result)))

    def test_invalid_column_raises(self, sample_df: pd.DataFrame) -> None:
        with pytest.raises(ValueError, match="Invalid filter condition"):
            filter_rows(sample_df, "nonexistent_col > 5")

    def test_malformed_condition_raises(self, sample_df: pd.DataFrame) -> None:
        with pytest.raises(ValueError, match="Invalid filter condition"):
            filter_rows(sample_df, "age >>> 30")

    def test_empty_condition_raises(self, sample_df: pd.DataFrame) -> None:
        with pytest.raises(ValueError, match="must not be empty"):
            filter_rows(sample_df, "")

    def test_whitespace_condition_raises(self, sample_df: pd.DataFrame) -> None:
        with pytest.raises(ValueError, match="must not be empty"):
            filter_rows(sample_df, "   ")
