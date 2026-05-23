"""
Command-line interface for csv-analyzer.

Usage
-----
  # print stats to the terminal
  python -m csv_analyzer stats data.csv

  # save stats to a file
  python -m csv_analyzer stats data.csv --output stats.csv

  # filter rows (result to stdout)
  python -m csv_analyzer filter data.csv "age > 30"

  # filter rows and save to a new CSV
  python -m csv_analyzer filter data.csv "salary >= 50000" --output filtered.csv
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

from .filter import filter_rows
from .stats import load_csv, summary_stats


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csv-analyzer",
        description="Compute statistics and filter rows in a CSV file.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # ── stats ──────────────────────────────────────────────────────────────────
    sp = sub.add_parser(
        "stats",
        help="Compute mean / median / std / min / max for every numeric column.",
    )
    sp.add_argument("input", help="Path to the input CSV file.")
    sp.add_argument(
        "--output", "-o",
        metavar="FILE",
        help="Write the statistics table to FILE instead of printing to stdout.",
    )

    # ── filter ─────────────────────────────────────────────────────────────────
    fp = sub.add_parser(
        "filter",
        help="Keep only rows that match a condition and write the result to a CSV.",
    )
    fp.add_argument("input", help="Path to the input CSV file.")
    fp.add_argument(
        "condition",
        help='Row filter in pandas query syntax, e.g. "age > 30".',
    )
    fp.add_argument(
        "--output", "-o",
        metavar="FILE",
        default="-",
        help="Output CSV file (default: stdout, use - for stdout explicitly).",
    )

    return parser


def run(argv: list[str] | None = None) -> int:
    """Parse *argv*, execute the requested command, return an exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    # ── load ───────────────────────────────────────────────────────────────────
    try:
        df = load_csv(args.input)
    except FileNotFoundError:
        print(f"Error: file not found: {args.input}", file=sys.stderr)
        return 1
    except pd.errors.EmptyDataError:
        print(f"Error: {args.input} is empty or has no columns.", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"Error reading CSV: {exc}", file=sys.stderr)
        return 1

    # ── stats ──────────────────────────────────────────────────────────────────
    if args.command == "stats":
        try:
            stats = summary_stats(df)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        if args.output:
            stats.to_csv(args.output, index=False)
            print(f"Stats written to {args.output}  ({len(stats)} column(s))")
        else:
            # pretty-print with the column name as the left-hand label
            print(stats.to_string(index=False))

    # ── filter ─────────────────────────────────────────────────────────────────
    elif args.command == "filter":
        try:
            result = filter_rows(df, args.condition)
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

        if args.output == "-":
            sys.stdout.write(result.to_csv(index=False))
        else:
            result.to_csv(args.output, index=False)
            print(
                f"{len(result)} row(s) matched → written to {args.output}  "
                f"(total input rows: {len(df)})"
            )

    return 0


def main() -> None:
    sys.exit(run())
