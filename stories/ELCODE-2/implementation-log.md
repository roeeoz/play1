## Summary

- Adds `ledger`, a new stdlib-only package under `src/ledger/`: `python -m ledger report FILE --month YYYY-MM [--base ILS|USD|EUR] [--top N] [--json]` totals one month of a CSV ledger by category in a base currency.
- Parser (`parse_csv` / `parse_lines`) validates every row and stops at the first bad one with `LedgerError(line, reason)`, where `line` is the physical line number in the file.
- Report (`monthly_report`) converts at the fixed `RATES` (ILS 1, USD 3.70, EUR 4.00) using `Decimal` only. It sums exact values and rounds each figure once, half to even.
- CLI exit codes: 0 for a report, 2 for usage errors or a file that cannot be opened, 3 for a bad row (`error: FILE:LINE: reason`). Malformed CSV, such as a quote that is never closed, and a file that is not UTF-8 also exit 3.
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

## Fixes after the first review

### What changed (`play1`)
- F-7add47f8: `csv.reader` now runs with `strict=True`. Any `csv.Error` becomes `LedgerError(line, "malformed CSV: …")`, where `line` is the line the record starts on. Before, a quote that was never closed silently swallowed every row after it and the total came out wrong. Now it is reported, for example `error: FILE:2: malformed CSV: unexpected end of data`, with exit 3. Tests: parser (an unclosed quote, a stray character after a closing quote) and CLI (exit 3 with the line).
- F-af8e3c6e: new CLI test for a Latin-1 file. It checks exit 3, an empty stdout, and stderr `error: {path}: not valid UTF-8`.
- F-09d76abb: only an empty line or a single whitespace-only cell counts as blank. A row of empty fields is now a bad row: `,,,,,` → `empty id`, `,,` → `expected 6 fields, got 3`. Tests added.
- F-ee1e620d: `missing column(s)` now names the header's physical line, so blank lines before it count. Scenario 7, with the header on line 1, is unchanged. An empty file is still `missing header` on line 1. Test added.

### Departures from the plan
- Two plan decisions are replaced to follow the story. Plan: whitespace-only cells across several fields count as blank. Now: only blank or whitespace-only lines do, as the story says. Plan: header errors are always on line 1. Now: the error gives the header's physical line, as the story defines line numbers.
- Added beyond the plan: strict CSV parsing and the `malformed CSV: …` reason. The text after `malformed CSV:` is Python's `csv` error message.

### What was run
- `pytest tests/test_ledger_parser.py tests/test_ledger_report.py tests/test_ledger_cli.py`: 59 passed (Python 3.11.9).
- By hand: an unclosed-quote file exits 3 with `error: FILE:2: malformed CSV: unexpected end of data`.

## Fixes after the second review

- F-471b5a0c: strict CSV parsing had started rejecting a quoted field followed by trailing spaces, e.g. `...,"rent, parking"  `. That case is accepted again. Trailing spaces and tabs are now stripped from each physical line, keeping its line ending, before the strict reader sees it. Line numbers don't change, and the trimmed fields are the same as before.
- Departure, kept on purpose: a quoted field with spaces between its closing quote and the next comma, such as `"x" ,memo`, is still reported as `malformed CSV: ',' expected after '"'` on its line, with exit 3. Accepting it would mean rewriting text that may sit inside a quoted field. It fails safe: no total comes out wrong, and the line is named.
- Side effect: trailing spaces at the end of a physical line inside a multi-line quoted memo are dropped. Memos are stripped anyway, and no figure depends on them.
- Tests: both cases are pinned in `tests/test_ledger_parser.py`. `pytest` on the three ledger test files: 61 passed (Python 3.11.9).
