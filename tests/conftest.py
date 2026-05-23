"""Shared fixtures for all test modules."""

import pandas as pd
import pytest


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Five employees across two numeric and two text columns."""
    return pd.DataFrame(
        {
            "name":       ["Alice", "Bob", "Charlie", "Dave", "Eve"],
            "department": ["Eng",   "HR",  "Eng",     "HR",   "Eng"],
            "age":        [25,      30,    35,         40,     45],
            "salary":     [50_000,  60_000, 70_000,   80_000, 90_000],
        }
    )


@pytest.fixture
def sample_csv(tmp_path: pytest.TempPathFactory, sample_df: pd.DataFrame):
    """Write sample_df to a temporary CSV and return the path."""
    path = tmp_path / "employees.csv"
    sample_df.to_csv(path, index=False)
    return path


@pytest.fixture
def no_numeric_csv(tmp_path: pytest.TempPathFactory) -> str:
    """A CSV that contains only text columns."""
    path = tmp_path / "text_only.csv"
    pd.DataFrame({"colour": ["red", "blue"], "shape": ["circle", "square"]}).to_csv(
        path, index=False
    )
    return str(path)
