# ERECHK-1 — implementation log

Monthly expense report from a CSV ledger: a new stdlib-only package `src/ledger/` and its
tests. The build follows `plan.md`. No existing file of the repository was changed.
`pyproject.toml` already discovers `src/ledger`, so `python -m ledger` works after the
usual `pip install -e ".[test]"`.

## Commits

| Work item | Commit message | What |
|---|---|---|
| t1 (AC 1–8) | `feat(ERECHK-1): t1 ledger model and CSV parser` | `model.py` (`Transaction`, `LedgerError`, `COLUMNS`, `CURRENCIES`), `parser.py` (`parse_lines`, `parse_csv`), the four fixtures under `tests/fixtures/ledger/`, `tests/test_ledger_parser.py` |
| t2 (AC 9–18) | `feat(ERECHK-1): t2 monthly report by category in a base currency` | `report.py` (`RATES`, `CategoryTotal`, `MonthlyReport.to_dict`, `monthly_report`), `tests/test_ledger_report.py` |
| t3 (AC 19–25) | `feat(ERECHK-1): t3 python -m ledger report command line` | `cli.py`, `__main__.py`, `tests/test_ledger_cli.py` (subprocess only, `[sys.executable, "-m", "ledger", ...]`, no `sys.path` changes) |

## How it maps to the plan

Built as planned: the same files, the same row-check order (field count → id → duplicate →
date → amount → currency → category), the same amount regex, and physical line numbers taken
from `csv.reader.line_num`. Money is summed exactly and each figure is rounded once with
`ROUND_HALF_EVEN`. Categories are sorted by (−|rounded total|, name) and then cut to `top`.
The CLI exits 2 for usage errors and unopenable or undecodable files, and 3 for a bad row.

Small points the plan left open:
- **Malformed CSV test**: the plan's example was `line contains NUL`, but Python 3.13 (this
  pod) accepts NUL bytes. The test triggers `csv.Error` with a field longer than
  `csv.field_size_limit()` instead. That gives `LedgerError(line, "malformed CSV: …")`, and
  the CLI exits 3.
- `monthly_report` also raises `ValueError` when `month` is not a `str` (it would otherwise
  be a `TypeError` from the regex).
- `MONTH_RE` is defined once in `report.py` and reused by the CLI's `--month` check.
- The usage-error messages come from the `report` subparser, so they read
  `ledger report: error: cannot open 'FILE': …`.

## Verification

- `pip install -q -e ".[test]"` then `pytest` at the repository root, Python 3.13.18 (the
  turn's virtualenv): **261 passed**, the existing suite included.
- The three ledger test files on Python 3.12 (CI's version) in a separate venv
  (`pytest` + `pip install --no-deps -e .`): all passed.
- Ran the command itself from the repository root:
  - `report tests/fixtures/ledger/sample.csv --month 2026-03` printed the 13 lines of AC 19
    and exited 0.
  - `--base USD --top 1 --json` printed the AC 20 object.
  - `--month 2026-05` ended in `categories: none`.
  - `bad_amount.csv` printed
    `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places`
    and exited 3.
  - A missing file, a directory, `--top 0` and no subcommand each exited 2 with nothing on
    stdout.

## Not verified / open

- Python 3.10, the declared minimum, is not on the pod. Nothing 3.11+-only is used.
- **Negative zero (open question from the plan, unchanged)**: a figure whose exact sum is
  negative but rounds to zero prints `-0.00`, as plain quantization gives. Example: a single
  −0.01 ILS reported in EUR. The story's rounding rule doesn't say to normalize it, so it is
  left as is for the reviewer to decide.
