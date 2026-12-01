# ELCODE-1 — implementation log

Monthly expense report from a CSV ledger: new stdlib-only package `ledger` under `src/`, run as `python -m ledger report FILE --month YYYY-MM [--base ILS|USD|EUR] [--top N] [--json]`.

## What was built

Commits on `halo/feat/elcode-1-20261201-113310`:

| Commit | Work item | Content |
|---|---|---|
| `ELCODE-1 t1: ledger model and CSV parser` | t1 (R1, R2) | `src/ledger/model.py` (`Transaction`, `LedgerError`, `parse_lines`, `parse_csv`), `src/ledger/__init__.py`, the four fixtures under `tests/fixtures/ledger/`, `tests/test_ledger_parse.py` |
| `ELCODE-1 t2: monthly report with fixed-rate conversion` | t2 (R3, R4) | `src/ledger/report.py` (`RATES`, `CategoryTotal`, `MonthlyReport`, `monthly_report`), `tests/test_ledger_report.py` |
| `ELCODE-1 t3: python -m ledger report command line` | t3 (R5) | `src/ledger/cli.py`, `src/ledger/__main__.py`, `tests/test_ledger_cli.py` (subprocess only, `[sys.executable, "-m", "ledger", ...]`, no `sys.path` changes) |
| `ELCODE-1 t1: report csv-level parse errors as LedgerError` | t1 follow-up | see "Departures" below |

The build follows the plan: field check order, strict amount syntax, header handling, BOM stripping in `parse_lines`, sorting on the rounded total, no `-0.00`, a local Decimal context (prec 28, `ROUND_HALF_EVEN`), exit codes 0/2/3, and a non-UTF-8 file → exit 3 with `error: FILE: not UTF-8 text`. No existing file was modified.

## Departures from the plan

- **CSV-level errors become `LedgerError`** (added after self-review). If the `csv` module itself rejects the input (a field beyond `csv.field_size_limit()`, or a NUL byte on Python 3.10), `parse_lines` now raises `LedgerError(line, "malformed CSV: …")`, where `line` is the line the row starts on. Without this, the CLI would print a traceback and exit 1 on such a file. Neither the story nor the plan covers this case. It is tested with a 200 000-character memo.
- The CLI reuses the month regex from `ledger.report` (`_MONTH_RE`) instead of defining it again. This is an internal detail only.

## What was run

- Turn virtualenv (Python 3.13.18): `pip install -q -e ".[test]"`, then `pytest`. **220 passed** at the final commit (whole suite, existing tests included).
- Python 3.12 (CI's version) and 3.11, in throwaway virtualenvs under `/tmp` (`pip install pytest`, then `pip install --no-deps -e .`): the three ledger test files gave **61 passed** on each. Python 3.10, the repo's stated minimum, is not on this pod and was not run.
- I ran the command by hand from the repo root:
  - `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` → exit 0, the 13 lines of scenario 19.
  - Same with `--base USD --top 1 --json` → exit 0, the JSON object of scenario 20.
  - `--month 2026-05` → exit 0, ends `income: 0.00` / `expense: 0.00` / `net: 0.00` / `categories: none`.
  - `bad_amount.csv` → exit 3, stderr `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places`.
  - These usage errors each gave exit 2, empty stdout and a message on stderr: no subcommand, missing `--month`, `--month 2026-13`, `--top 0`, `--base GBP`, a missing file, a directory.
  - `report --help` → exit 0, documents `--month`. A Latin-1 file → exit 3, `not UTF-8 text`.
- `head -c 3 tests/fixtures/ledger/bom_blank.csv | od -An -tx1` → `ef bb bf`. `empty.csv` is 0 bytes.
- `git diff --name-status origin/main...HEAD`: only `A` entries, under `src/ledger/`, `tests/test_ledger_*.py`, `tests/fixtures/ledger/` and `stories/ELCODE-1/`. No `M` or `D` entries.
- Imports in `src/ledger/`: `argparse`, `csv`, `dataclasses`, `datetime`, `decimal`, `json`, `os`, `re`, `sys`, `typing`, `__future__` and `ledger` itself. All are standard library.
- There is no `CI_FAIL` file. No linter or formatter is configured in the repo, so none was run.

## Not verified / for the reviewer

- Python 3.10 was not run (see above).
- As the story requires, figures are rounded independently, so income + expense can differ from net by 0.01.
- The `stories/ELCODE-1/` folder (plan, summary, approval, this log) merges with the code, as earlier stories' folders did.
