## Summary

- Adds `ledger`, a new stdlib-only package under `src/ledger/`: `python -m ledger report FILE --month YYYY-MM [--base ILS|USD|EUR] [--top N] [--json]` totals one month of a CSV ledger by category in a base currency.
- Parser (`parse_csv` / `parse_lines`) validates every row and stops at the first bad one with `LedgerError(line, reason)`, where `line` is the physical line number in the file.
- Report (`monthly_report`) converts at the fixed `RATES` (ILS 1, USD 3.70, EUR 4.00) using `Decimal` only. It sums exact values and rounds each figure once, half to even.
- CLI exit codes: 0 for a report, 2 for usage errors or a file that cannot be opened, 3 for a bad row (`error: FILE:LINE: reason`).
- No existing file changes. Tests are in `tests/test_ledger_{parser,report,cli}.py`, with fixtures under `tests/fixtures/ledger/`.

## Build

### What changed (`play1`)
- `src/ledger/`: `__init__.py`, `__main__.py`, `model.py` (Transaction, LedgerError, COLUMNS, CURRENCIES), `parser.py`, `report.py` (RATES, CategoryTotal, MonthlyReport, monthly_report, validate_month), `cli.py`.
- `tests/fixtures/ledger/`: `sample.csv`, `bom_blank.csv` (with BOM), `empty.csv` (0 bytes) and `bad_amount.csv`, all written byte-exact with LF line endings.
- `tests/test_ledger_parser.py` (scenarios 1–8), `tests/test_ledger_report.py` (9–18), `tests/test_ledger_cli.py` (19–25, run via `subprocess` with `sys.executable -m ledger`).

### What was run
- `pip install -e ".[test]"` in the turn's virtualenv (Python 3.11.9).
- `pytest tests/test_ledger_parser.py tests/test_ledger_report.py tests/test_ledger_cli.py`: 52 passed.
- By hand: the Scenario 19 command prints the exact 13 lines. `--base USD --top 1 --json` prints the Scenario 20 object. `bad_amount.csv` exits 3 with the exact stderr. A missing file exits 2 with a usage message.

### Not verified here
- The full suite and CI on Python 3.12 are left to the later steps. Locally only Python 3.11 was used.
- No screenshots: this is a terminal command, and the output above is the evidence.

### Departures from the plan
- None in behaviour. Every choice in the plan's "Departures" section was built as written: rounded-total ordering, the check order, `-0.00` printed as `0.00`, blank lines before the header skipped, `UnicodeDecodeError` exiting 3, and `ValueError` for a currency missing from custom rates.
