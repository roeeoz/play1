# ELCODE-1 — Monthly expense report from a CSV ledger (`python -m ledger report`)

## Context

The story adds a new stdlib-only package `ledger` to `roeeoz/play1`. It parses a
UTF-8 CSV ledger, totals one month by category in a base currency (fixed rates,
`Decimal` throughout, rounded once with `ROUND_HALF_EVEN`) and exposes this as
`python -m ledger report FILE --month YYYY-MM [--base] [--top] [--json]`. A bad
row is reported by its physical line number. There are three dependent work items:
t1 parser, t2 report, t3 CLI.

What the repo gives us (checked):
- `pyproject.toml` has `[tool.setuptools.packages.find] where = ["src"]`, so
  `src/ledger/` (with an `__init__.py`) is picked up with **no change to
  pyproject**. Story: "no changes to any existing file".
- `.factory/testing.md`: the only gate is `pip install -e ".[test]" && pytest`
  on Python 3.12, with no conftest and no `sys.path` tricks. Tests import the
  installed package.
- Existing tests keep their fixtures in `tests/fixtures/` (flat). The story names
  `tests/fixtures/ledger/…`, so we add that subfolder.
- Existing subprocess tests (`tests/test_play1_cli.py`) use
  `REPO_ROOT = Path(__file__).resolve().parent.parent` and `subprocess.run(..., capture_output=True, text=True)`.
  We reuse that pattern.
- No `src/ledger/` and no `tests/test_ledger_*.py` exist. No `.factory/memory/`.

## Files (all new; no existing file is touched)

```
src/ledger/__init__.py      # re-exports public API
src/ledger/model.py         # t1: Transaction, LedgerError, CURRENCIES, parse_lines, parse_csv
src/ledger/report.py        # t2: RATES, CategoryTotal, MonthlyReport, monthly_report
src/ledger/cli.py           # t3: argparse, main(argv=None) -> int
src/ledger/__main__.py      # raise SystemExit(main())
tests/fixtures/ledger/sample.csv
tests/fixtures/ledger/bom_blank.csv
tests/fixtures/ledger/empty.csv       # zero bytes
tests/fixtures/ledger/bad_amount.csv
tests/test_ledger_parse.py  # t1
tests/test_ledger_report.py # t2
tests/test_ledger_cli.py    # t3
```

Suggested commits, one per work item: t1 (model + parse tests + fixtures), t2,
t3. Each message starts with `ELCODE-1:`.

## t1 — `src/ledger/model.py`

- `CURRENCIES = ("ILS", "USD", "EUR")`, `COLUMNS = ("id","date","amount","currency","category","memo")`.
- `@dataclass(frozen=True) class Transaction: id: str; date: datetime.date; amount: Decimal; currency: str; category: str; memo: str`.
- `class LedgerError(Exception)`: `__init__(self, line: int, reason: str)` stores
  `self.line` and `self.reason` and calls `super().__init__(line, reason)`.
  `__str__` returns `f"line {self.line}: {self.reason}"`.
- `parse_csv(path)`: `open(path, encoding="utf-8-sig", newline="")`, then
  `return parse_lines(f)`.
- `parse_lines(lines)`: `reader = csv.reader(lines)`. Use `reader.line_num`
  after each record as the physical line number. This counts blank lines, and for
  a quoted multi-line field it is the record's last line.
  - **Header**: the first record (line 1). If there is no record, or the first
    record is blank, raise `LedgerError(1, "missing header")`. Names are
    stripped. The BOM is removed only by `parse_csv`'s `utf-8-sig`; `parse_lines`
    does no BOM handling of its own. Each of the six names maps to its first
    index. Unknown columns are ignored. If any are missing, raise
    `LedgerError(1, "missing column(s): " + ", ".join(missing in COLUMNS order))`.
  - **Blank records after the header**: `row == []`, or a single field that is
    empty after stripping. These are skipped.
  - **Per row**, checks run in this order and the first failure raises:
    1. `len(row) != len(header)` → `expected {len(header)} fields, got {len(row)}`
    2. strip every field
    3. id empty → `empty id`
    4. date must fully match `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` (ASCII digits, so not
       `\d`), else `date '{raw}' is not YYYY-MM-DD`. Then
       `datetime.date(y, m, d)`, and on `ValueError` → `date '{raw}' is not a calendar date`.
    5. amount must fully match `^[+-]?[0-9]+(\.[0-9]+)?$`, else
       `amount '{raw}' is not a number`. This rejects `NaN`, `Infinity`, `1e3`,
       `1_000` and `.5`, all of which `Decimal()` would accept. If the fraction
       is longer than 2 digits → `amount '{raw}' has more than 2 decimal places`.
       Then `Decimal(raw)`, which keeps the text's exponent (`12000.00`). If
       `== 0` → `amount must not be zero`.
    6. currency not in `CURRENCIES` (case-sensitive) → `unknown currency '{raw}'`
    7. category empty → `empty category`
    8. id already seen → `duplicate id '{id}' (first seen on line {n})`. Track
       `seen: dict[str, int]`.
  - `{raw}` is the stripped field text.
  - Returns `list[Transaction]` in file order.

### Fixtures
- `sample.csv`: the header, then `t001`…`t009`. The March rows produce the totals
  in Scenarios 9, 10 and 20, and use all three currencies:
  ```
  id,date,amount,currency,category,memo
  t001,2026-02-27,-99.99,ILS,groceries,late Feb shop
  t002,2026-03-01,12000.00,ILS,salary,March salary
  t003,2026-03-02,-1500.00,ILS,rent,
  t004,2026-03-05,-310.50,ILS,groceries,market
  t005,2026-03-09,250.00,USD,freelance,invoice 17
  t006,2026-03-12,-120.00,USD,software,"IDE, yearly"
  t007,2026-03-18,-450.00,ILS,groceries,supermarket
  t008,2026-03-25,-80.25,EUR,travel,train
  t009,2026-04-01,-200.00,ILS,utilities,April power
  ```
  In ILS: freelance 925.00, software -444.00, travel -321.00, groceries -760.50
  (2 rows); income 12925.00, expense -3025.50, net 9899.50. In USD: salary 3243.24,
  freelance 250.00, income 3493.24, expense -817.70, net 2675.54. Check these with
  the tests rather than by hand.
- `bom_blank.csv`: a UTF-8 BOM, the header, a blank line, row 1 with an empty memo,
  a whitespace-only line, row 2 with memo `"rent, March"`. Write it with Python
  bytes (`b"\xef\xbb\xbf..."`) so the BOM is certain.
- `empty.csv`: 0 bytes.
- `bad_amount.csv`: header, a valid row (line 2), then a row with amount `-2.505`
  (line 3).

### `tests/test_ledger_parse.py`
Covers Scenarios 1–8. Most error cases are inline `io.StringIO` text through
`parse_lines`, parametrized over each reason, asserting `.line`, `.reason` and
`str(err)`. Also covered: header-order permutation with padded fields and an
extra column; header-only → `[]`; duplicate id across a blank line (line numbers
count the blank); parsing stops at the first bad row (a later bad row is not the
one reported); `parse_csv` on the fixtures, including `empty.csv`; `Transaction`
is frozen (`FrozenInstanceError`); and the field types.

## t2 — `src/ledger/report.py`

- `RATES = {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}`.
- `@dataclass(frozen=True) class CategoryTotal: name: str; total: Decimal; count: int`.
- `@dataclass(frozen=True) class MonthlyReport: month, base, count, income, expense, net, categories: list[CategoryTotal]`.
  `categories` is a list, so equality with list literals holds (Scenario 9).
  `to_dict()` returns keys in the order `month, base, count, income, expense, net, categories`.
  Amounts are `str()`, and categories are `{"name", "total", "count"}`.
- `monthly_report(transactions, month, base="ILS", top=None, rates=RATES)`:
  1. Validate first. All failures raise `ValueError`, never `LedgerError`:
     - month must fully match `^[0-9]{4}-(0[1-9]|1[0-2])$`
     - `base in rates`
     - `top is None or top >= 1`
  2. Select transactions with `f"{t.date:%Y-%m}" == month`.
  3. Inside `decimal.localcontext()`, set `prec=28` and rounding
     `ROUND_HALF_EVEN`. This keeps the result independent of the caller's global
     context. Convert each as `t.amount * rates[t.currency] / rates[base]` (exact
     to 28 digits). Sum the exact values into income (>0), expense (<0), net, and
     per category (sum, count). There is no extra check for a currency missing
     from a custom `rates`; the plain dict lookup fails as it fails.
  4. Round every figure once and on its own with
     `x.quantize(Decimal("0.01"), ROUND_HALF_EVEN)`, and nothing else
     (Scenario 11). An empty month gives `0.00` everywhere because the sum
     starts as `Decimal(0)` (Scenarios 12 and 15).
  5. Sort categories by `(-abs(total), name)`, where `total` is the
     `CategoryTotal.total` that is reported (the rounded figure). Then slice
     `[:top]` if `top` is set.
- `src/ledger/__init__.py` re-exports `Transaction, LedgerError, parse_csv, parse_lines, RATES, CategoryTotal, MonthlyReport, monthly_report`.

### `tests/test_ledger_report.py`
Covers Scenarios 9–18:
- sample March ILS, all fields and category order; base USD; 0.05 ILS→EUR once
  (0.01) and three times (0.04); 5/-2 → `"5.00"/"-2.00"/"3.00"`
- top=2, top=99, top=None; a tie ordered by name; `2026-05` zero report and its
  exact `to_dict()`; `2026-02` → only groceries -99.99
- custom rates (10 USD @2 → 20.00); parametrized bad months, bad base, top=0/-1
  → `ValueError`

Build the transactions with `parse_csv(REPO_ROOT/"tests/fixtures/ledger/sample.csv")`
or construct `Transaction(...)` directly.

## t3 — `src/ledger/cli.py`, `src/ledger/__main__.py`

- `argparse.ArgumentParser(prog="python -m ledger")` with
  `add_subparsers(dest="command", required=True)`. Subcommand `report` takes:
  - positional `FILE`
  - `--month` (required, `type=_month`: the same regex, raising
    `argparse.ArgumentTypeError`)
  - `--base` (`choices=["ILS","USD","EUR"]`, default `ILS`)
  - `--top` (`type=_positive_int`, ≥1)
  - `--json` (store_true)

  Help texts document each option, so `report --help` shows `--month`.
  argparse already exits 2 with usage on stderr for the usage errors.
- `main(argv=None) -> int`:
  - `parse_csv(args.FILE)`. On `OSError` → `parser.error(f"cannot open {FILE}: {e.strerror or e}")`,
    which exits 2 with nothing on stdout.
  - On `LedgerError` → write `f"error: {FILE}:{e.line}: {e.reason}\n"` to stderr
    and return 3.
  - Nothing else is caught (see Decisions).
  - Otherwise build the report and write the output only after everything has
    succeeded, so error paths never touch stdout.
- Text output, one `print` per line:
  - `month: …`, `base: …`, `transactions: {count}`, `income: …`, `expense: …`, `net: …`
  - then `categories:` followed by `  {name}: {total} ({count})` lines, or
    `categories: none` when the list is empty
- JSON output: `json.dumps(report.to_dict(), indent=2)` plus a newline.
- `__main__.py`: `from ledger.cli import main` and `raise SystemExit(main())`.

### `tests/test_ledger_cli.py`
Covers Scenarios 19–25. A helper runs
`subprocess.run([sys.executable, "-m", "ledger", *args], cwd=REPO_ROOT, capture_output=True, text=True, timeout=30)`.
There is no `sys.path` manipulation. The cwd is the repo root, which has no
top-level `ledger/` directory, so the installed package is imported. Cases:
- exact 13-line stdout and empty stderr for March
- `--base USD --top 1 --json` → `json.loads(stdout) == {...}`
- `2026-05` tail lines
- parametrized usage errors: no subcommand, missing `--month`, `--month 2026-13`,
  `--top 0`, `--base GBP`, a missing file. Each gives rc 2, stdout `""` and
  non-empty stderr.
- `bad_amount.csv` → rc 3, stdout `""`, stderr exactly
  `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places\n`
- `report --help` → rc 0 and `--month` in stdout

## Decisions and assumptions (the story does not specify these)

- The first record is the header (line 1). A file whose first line is blank
  fails with `LedgerError(1, "missing header")`, even if a header follows.
- Field-count mismatch is measured against the header's own field count, extra
  columns included. Rows after the header that are entirely blank or whitespace
  are skipped. A row of only commas (`,,,,,`) is not blank and fails with
  `empty id`.
- The order of checks within a row is fixed as listed (count, id, date, amount,
  currency, category, duplicate).
- The amount grammar is plain `[+-]digits[.digits]`, with no exponent,
  underscores or leading `.`. A trailing zero beyond two places (`1.500`) counts
  as "more than 2 decimal places", matching the text rule.
- "Ordered by absolute total" uses `CategoryTotal.total`, the rounded figure the
  report holds and shows. Two categories whose exact sums differ by less than a
  cent but round to the same total are ordered by name. With the default ILS
  base every total is exact anyway.
- Figures are only quantized, as Scenario 11 says. A negative exact sum that
  rounds to zero (possible only in a non-ILS base, e.g. -0.01 ILS in EUR =
  -0.0025) keeps its sign and shows as `-0.00`.
- A currency missing from a custom `rates` mapping gets no dedicated error; the
  lookup's own `KeyError` propagates. Not tested.
- The CLI catches only `OSError` (exit 2, per Scenario 22) and `LedgerError`
  (exit 3, per Scenario 23). A non-UTF-8 file is not handled: Python's traceback
  and exit 1. No scenario names this case.
- JSON is pretty-printed (`indent=2`). The story only requires that it parses.
- No console-script entry is added: the story says `python -m ledger` and forbids
  changes to existing files, pyproject included.

## Facts checked while planning

- `pyproject.toml` contains `[tool.setuptools.packages.find] where = ["src"]`
  and `testpaths = ["tests"]`, so the new package and tests need no manifest edit.
- The repo root has no `ledger/` directory, so `python -m ledger` run from the
  root (cwd on `sys.path`) imports the installed package.
- `csv.reader(...).line_num` counts blank lines, and for a quoted field that
  spans lines it gives the record's last line. Checked on Python 3.12:
  `h`, blank, `   `, `x` → lines 1, 2, 3, 4.
- `add_subparsers(required=True)` with no subcommand → argparse prints usage and
  an error to stderr and exits 2. Checked.

## Verification

From `/workspace/play1-79db628f23`, after creating `src/ledger/`, run the
editable install as the gate does (`pip install -e ".[test]"`) before `pytest`,
so the new package is installed whatever was installed before.
```
pip install -q -e ".[test]" && pytest
python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03
python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03 --base USD --top 1 --json
python -m ledger report tests/fixtures/ledger/bad_amount.csv --month 2026-03; echo $?   # 3
```
The full suite, existing tests included, must pass. Record the results in
`stories/ELCODE-1/implementation-log.md`. This is the platform's plan-folder log,
which the build keeps beside `plan.md`. It is not product code, it does not open
a merge request on its own, and it is not one of the story's deliverables.
