# ELCODE-1 — implementation log

Monthly expense report from a CSV ledger: a new stdlib-only package `ledger`
(`src/ledger/`) and `python -m ledger report FILE --month YYYY-MM [--base ILS|USD|EUR] [--top N] [--json]`.

## What was built

One commit per work item, as the plan suggested. Every file is new. No existing
file changed: `pyproject.toml`'s `packages.find where = ["src"]` already picks up
the package.

| Commit | Work item | Files |
|---|---|---|
| `ELCODE-1: t1 ledger model and CSV parser` | t1 (R1, R2) | `src/ledger/model.py`, `src/ledger/__init__.py`, `tests/fixtures/ledger/{sample,bom_blank,empty,bad_amount}.csv`, `tests/test_ledger_parse.py` |
| `ELCODE-1: t2 monthly report` | t2 (R3, R4) | `src/ledger/report.py`, `src/ledger/__init__.py` (re-exports), `tests/test_ledger_report.py` |
| `ELCODE-1: t3 python -m ledger report command line` | t3 (R5) | `src/ledger/cli.py`, `src/ledger/__main__.py`, `tests/test_ledger_cli.py` |
| `ELCODE-1: parse quoted fields after padding; report a row at its first line` | review round 1 | `src/ledger/model.py`, `tests/test_ledger_parse.py` |
| `ELCODE-1: reject an unterminated quote or text after a closing quote as a bad row` | review round 2 | `src/ledger/model.py`, `tests/test_ledger_parse.py` |

- **t1** `Transaction` (a frozen dataclass), `LedgerError(line, reason)` with
  `str()` returning `line N: reason`, `parse_lines(lines)` and `parse_csv(path)`
  (`utf-8-sig`, `newline=""`, delegates to `parse_lines`). Line numbers come from
  `csv.reader.line_num`, so blank lines count. The row checks run in the plan's
  order: field count, id, date, amount, currency, category, duplicate. The
  amount grammar is `[+-]digits[.digits]`, so `NaN`, `Infinity` and `1e3` are
  "not a number".
- **t2** `RATES`, `CategoryTotal`, `MonthlyReport` (with `to_dict()`) and
  `monthly_report(transactions, month, base="ILS", top=None, rates=RATES)`. The
  sums are exact inside a local Decimal context (prec 28, half-even), so the
  caller's global context has no effect. Each figure is quantized once, on its
  own. Categories are sorted by `(-abs(total), name)` and then sliced to `top`.
  A bad month, base or top raises `ValueError`.
- **t3** argparse with a required subcommand. Usage errors exit 2. A FILE that
  cannot be opened (`OSError`) goes through `parser.error` and also exits 2. A
  `LedgerError` writes `error: FILE:LINE: REASON` to stderr and exits 3. Output
  is written only after everything has succeeded, so the error paths leave
  stdout empty. JSON is printed with `indent=2`.

## Review round 1 (factory findings F-c01cbc6a, F-34bbe3fe), both fixed

- **F-c01cbc6a: padded rows with quoted fields.** The reader now runs with
  `csv.reader(..., skipinitialspace=True)`. Before, `t010, 2026-03-03, -45.00, ILS, dining, "pizza, beer"`
  split into 7 fields, and `, "groceries"` kept its quotes, which made it a
  separate category and gave a wrong total with no error. Blank and
  whitespace-only lines are still skipped. New test:
  `test_padded_row_with_quoted_fields`.
- **F-34bbe3fe: line of a multi-line record.** A row is now reported at the
  physical line it **starts** on: the previous record's `line_num` + 1. This is
  a **departure from the plan**, which chose the record's last line. The story
  asks for the physical line so the user can find the bad row, and the row's
  first line is where it is. The duplicate-id message ("first seen on line N")
  uses the same start line. Nothing changes for rows on a single line, so all
  earlier scenario results are the same. New tests: a bad row after a multi-line
  memo, a bad row that has a multi-line memo, and a duplicate across a
  multi-line memo.
- All four new tests fail on the previous `model.py` and pass on the fixed one
  (checked with `git stash`).

## Review round 2 (factory finding F-bd3a780e), fixed

- **The problem:** once round 1 allowed quotes after padding, a memo that opened
  a quote and never closed it, e.g. `t1, 2026-03-01, 1, ILS, food, "pizza`,
  silently absorbed every later row into that memo. The report then exited 0
  with wrong totals. Unpadded rows behaved the same way even before round 1.
- **The fix:** the reader now runs with `strict=True`. Any `csv.Error` becomes
  a `LedgerError` at the line where the record starts (the header is line 1),
  with the reason `malformed CSV: <csv's message>`. For the case above, the CLI
  prints `error: FILE:2: malformed CSV: unexpected end of data` and exits 3.
  The reason passes on csv's own message rather than a fixed text, because
  that message is worded by Python and could differ between versions.
- **Decision on trailing padding:** strict mode also rejects text after a
  closing quote. That includes a space, as in `"pizza, beer" ` at the end of a
  line, or `"food" ,m`. Such a row is now a bad row reported by its line, not
  a silent guess. Padding **before** a quoted field and around unquoted fields
  is still accepted and trimmed, as Scenario 2 requires. I removed the trailing
  space from round 1's `test_padded_row_with_quoted_fields`. A reviewer who
  would rather accept trailing spaces after a closing quote can raise it. That
  would need extra handling on top of strict mode, because csv offers no
  option for it.
- **New tests:** an unterminated quote with padding (line 2) and without
  padding (after a blank line, line 4); text after a closing quote, three
  forms; an unterminated quote in the header (line 1). All six fail on the
  previous `model.py` and pass now.

## Departures from the plan

- A row is reported at its first physical line (see review round 1 above).
- `report.py` has a small public helper, `is_month(text)`. The CLI's `--month`
  type uses it, so the month rule exists in one place only. The plan said the
  CLI should use "the same regex".
- `--base` takes its choices from `model.CURRENCIES` instead of a second literal
  list.

## What was run (Python 3.12.15, the turn's virtualenv)

- `pip install -q -e ".[test]" && pytest` (the repo's gate) → **250 passed** in the first build, **254 passed** after review round 1, **260 passed** after review round 2.
  This is the whole suite, the existing tests included. The new tests are 45 in
  `test_ledger_parse.py`, 29 in `test_ledger_report.py` and 13 in
  `test_ledger_cli.py`.
- Ran the command by hand from the repo root:
  - `report tests/fixtures/ledger/sample.csv --month 2026-03` printed exactly the
    13 lines of Scenario 19, rc 0.
  - `... --base USD --top 1 --json` printed income 3493.24, expense -817.70,
    net 2675.54 and salary 3243.24, rc 0.
  - `--month 2026-05` ended with `categories: none`, rc 0.
  - `bad_amount.csv` printed `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places`, rc 3.
  - A missing file and `--top 0` each gave usage on stderr, rc 2.
  - `report --help` lists `--month`.
- Built a wheel (`pip wheel --no-deps .`). It contains `ledger/{__init__,__main__,cli,model,report}.py`,
  so a non-editable install also ships the package.
- No linter or formatter is configured in this repository (`.factory/testing.md`),
  so none was run.

## Decisions to note for review (from the plan, kept as built)

- A file whose first line is blank fails with `LedgerError(1, "missing header")`.
- A row of only commas is not a blank line, so it fails with `empty id`.
- A trailing zero past two places (`1.500`) counts as "more than 2 decimal places".
- The category order uses the rounded total that is shown. A negative exact sum
  that rounds to zero in a non-ILS base shows as `-0.00`.
- A currency missing from a custom `rates` mapping raises a plain `KeyError`.
- A non-UTF-8 ledger file is not handled. It ends in Python's traceback with
  exit 1, because no scenario names this case.

## Not verified here

- CI on the merge request (GitHub Actions `test` job) is the record for the head
  commit. Only the local run above was done in this session.
