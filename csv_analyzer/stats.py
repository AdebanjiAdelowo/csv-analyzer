"""Summary statistics over numeric columns of a CSV / DataFrame."""

from pathlib import Path

import pandas as pd


def load_csv(path: str | Path) -> pd.DataFrame:
    """Read a CSV file and return a DataFrame."""
    return pd.read_csv(path)


def summary_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute mean, median, std, min, and max for every numeric column.

    Returns a DataFrame with one row per numeric column and one column per
    statistic (column-oriented layout, suitable for writing back to CSV).

    Raises ValueError if the DataFrame contains no numeric columns.
    """
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        raise ValueError("No numeric columns found in the input CSV.")

    stats = numeric.agg(["mean", "median", "std", "min", "max"])
    # transpose: rows = original columns, columns = statistics
    return stats.T.rename_axis("column").reset_index()
