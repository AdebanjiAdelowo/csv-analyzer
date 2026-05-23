"""Row filtering using pandas query expressions."""

import pandas as pd


def filter_rows(df: pd.DataFrame, condition: str) -> pd.DataFrame:
    """
    Return the rows of *df* that satisfy *condition*.

    *condition* uses pandas query syntax, e.g.:
        "age > 30"
        "salary >= 50000 and department == 'Engineering'"
        "name.str.startswith('A')"

    Raises ValueError if the condition string is syntactically invalid or
    references a column that does not exist.
    """
    if not condition or not condition.strip():
        raise ValueError("Filter condition must not be empty.")
    try:
        return df.query(condition).reset_index(drop=True)
    except Exception as exc:
        raise ValueError(f"Invalid filter condition {condition!r}: {exc}") from exc
