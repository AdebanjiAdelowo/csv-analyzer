# csv-analyzer

A small command-line tool for computing summary statistics and filtering rows in a CSV file, built on pandas.

## Features

- `stats`: mean, median, standard deviation, min, and max for every numeric column
- `filter`: keep rows matching a condition written in pandas query syntax

## Installation

Requires Python 3.11+.

```bash
git clone https://github.com/AdebanjiAdelowo/csv-analyzer.git
cd csv-analyzer
pip install -r requirements.txt
```

There is no packaged entry point; the tool is run as a module with `python -m csv_analyzer`.

## Usage

```bash
# print stats to the terminal
python -m csv_analyzer stats data.csv

# save stats to a file
python -m csv_analyzer stats data.csv --output stats.csv

# filter rows (result to stdout)
python -m csv_analyzer filter data.csv "age > 30"

# filter rows and save to a new CSV
python -m csv_analyzer filter data.csv "salary >= 50000" --output filtered.csv
```

`--output` / `-o` is accepted by both subcommands. For `filter`, it defaults to `-` (stdout); for `stats`, omitting it prints a formatted table instead of writing a file.

Filter conditions use pandas `DataFrame.query()` syntax, for example:

```
"age > 30"
"salary >= 50000 and department == 'Engineering'"
"name.str.startswith('A')"
```

### Errors

The CLI returns a non-zero exit code and prints a message to stderr for: a missing input file, an empty or columnless CSV, a `stats` call on a CSV with no numeric columns, and an invalid or malformed filter condition.

## Project structure

```
csv-analyzer/
├── csv_analyzer/
│   ├── __main__.py   : module entry point
│   ├── cli.py         : argument parsing and command dispatch
│   ├── stats.py       : CSV loading and summary statistics
│   └── filter.py      : row filtering via pandas query
├── tests/
│   ├── conftest.py    : shared fixtures
│   ├── test_cli.py     : end-to-end CLI tests
│   ├── test_stats.py   : unit tests for stats.py
│   └── test_filter.py  : unit tests for filter.py
├── requirements.txt
└── .github/workflows/tests.yml
```

## Running tests

```bash
pytest -v
```

41 tests covering the CLI, stats, and filter modules; all pass locally against pandas 2.x on Python 3.12.

## CI

A GitHub Actions workflow (`.github/workflows/tests.yml`) runs the test suite on every push and pull request, on Python 3.11 and 3.12.
