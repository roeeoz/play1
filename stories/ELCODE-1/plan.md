# Plan — ELCODE-1: monthly expense report from a CSV ledger (`python -m ledger report`)

## Context

ELCODE-1 adds a new package, `ledger`, to `roeeoz/play1`. It uses only the standard library. It reads a UTF-8 CSV ledger and prints one month's income, expense, net and per-category totals in a base currency. Money stays `Decimal` from start to end, and the exchange rates are fixed. A bad row is reported by its line number instead of producing a wrong total.

The story has three dependent work items: t1 is the model and CSV parser (R1, R2), t2 is the monthly report (R3, R4), and t3 is the command line (R5). The work branch is `halo/feat/elcode-1-20261216-121005`, and it merges into `main`. The story's AC 1–25 are the contract. Out of scope: other file formats, live rates, configuration, charts, third-party dependencies, and **any change to an existing file**.

## Research findings (verified in the checkout)

- **Manifest:**
  - `pyproject.toml:25` has `where = ["src"]` under `[tool.setuptools.packages.find]`, so a new `src/ledger/` is discovered without a manifest change.
  - `pyproject.toml:28` has `testpaths = ["tests"]`, so new `tests/test_ledger_*.py` files are collected automatically.
  - `pyproject.toml:10` has `requires-python = ">=3.10"`, so 3.11+ APIs are not allowed. In particular, `date.fromisoformat` accepts more formats from 3.11 on and is not used.
- **Gate** (`.factory/testing.md`, `.github/workflows/ci.yml`): `pip install -e ".[test]"`, then `pytest`, on Python 3.12. The only test layer is `package-api` (`pytest`, `runBy: canonical-gate`). The suite has no `conftest.py` and never touches `sys.path`.
- **PR layout gate** (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`): Python source goes under `src/`, tests under `tests/`, and no file may exceed 200 KB. The repository has no `CHANGELOG.md` and no rule that requires one, so no existing file needs to change.
- **Conventions:**
  - Modules open with a docstring and `from __future__ import annotations` (`src/testbed_utils/dateutils.py`, `numsummary.py`).
  - Fixtures are resolved through `pathlib.Path(__file__).parent / "fixtures"` (`tests/test_num_summary_cli.py:11`).
- **Nothing exists yet:** there is no `ledger` package, no `tests/test_ledger_*` and no `tests/fixtures/ledger/`.
- **Plan folder:** the platform writes this plan into `stories/ELCODE-1/plan.md`. The build only adds `stories/ELCODE-1/implementation-log.md` there, which is the platform's own record. No source or test goes in that folder, and it is not part of the product change.

## Locked decisions

- **Layout:** these files are all new.
  - `src/ledger/__init__.py` re-exports the public API.
  - `src/ledger/model.py` holds `Transaction`, `LedgerError` and `CURRENCIES = ("ILS", "USD", "EUR")`.
  - `src/ledger/parser.py` holds `parse_lines` and `parse_csv`.
  - `src/ledger/report.py` holds `RATES`, `CategoryTotal`, `MonthlyReport`, `monthly_report` and `validate_month`.
  - `src/ledger/cli.py` holds `main(argv=None) -> int`.
  - `src/ledger/__main__.py` holds `raise SystemExit(main())`.
- **No console script** is added to `pyproject.toml`, because that would change an existing file. The entry point is `python -m ledger` only.
- **Standard library only, Python 3.10 compatible.** Regexes use `[0-9]`, not `\d`.

### Parser rules (t1, AC 1–8)

- **Entry points:** `parse_csv(path)` opens the file with `encoding="utf-8-sig", newline=""` and returns `parse_lines(f)`. `parse_lines(lines)` runs `csv.reader(lines)`. The BOM is handled only by `utf-8-sig` in `parse_csv` (AC 8).
- **Line numbers:** before each `next(reader)`, set `start = reader.line_num + 1`. That value is the row's line. It counts blank lines, because `csv.reader` returns `[]` for them.
- **Header:** the first row, at line 1.
  - If there is no row at all, raise `LedgerError(1, "missing header")`.
  - Names are stripped and mapped by name to their index, so column order does not matter. Columns beyond the six are ignored.
  - Missing names are listed in canonical order: `missing column(s): id, date, …`.
- **Blank rows after the header:** a row that is `[]`, or a single field that is empty after `strip()`, is skipped.
- **Each data row is checked in this order.** A row with several faults reports the first. The story does not fix an order.
  1. If `len(row) != len(header)`, the reason is `expected {n} fields, got {m}`.
  2. Strip every field.
  3. An empty id gives `empty id`.
  4. **Date:** if it does not fully match `[0-9]{4}-[0-9]{2}-[0-9]{2}`, the reason is `date '{s}' is not YYYY-MM-DD`. If `datetime.date(y, m, d)` then raises `ValueError`, the reason is `date '{s}' is not a calendar date`.
  5. **Amount:**
     - If it does not fully match `-?[0-9]+(?:\.[0-9]+)?`, the reason is `amount '{s}' is not a number`. This covers `abc`, `NaN`, `Infinity` and empty text.
     - If `Decimal(s).as_tuple().exponent < -2`, the reason is `amount '{s}' has more than 2 decimal places`.
     - If the value is zero, the reason is `amount must not be zero`.
     - The value keeps the text's exponent, so `12000.00` stays `Decimal("12000.00")`.
  6. A currency not in `CURRENCIES` (compared case-sensitively) gives `unknown currency '{s}'`.
  7. An empty category gives `empty category`.
  8. A repeated id gives `duplicate id '{id}' (first seen on line {n})`. A dict maps each id to the line where it first appeared.
- **Messages:** quotes are literal `'…'` in f-strings, not `repr()`. Parsing stops at the first error. A `csv.Error`, which is not reachable by any AC, is left to propagate.
- **`Transaction`:** `@dataclass(frozen=True)` with the fields `id, date, amount, currency, category, memo`.
- **`LedgerError(Exception)`:** `__init__(line, reason)` sets `.line` and `.reason`, and `__str__` returns `f"line {line}: {reason}"`.

### Report rules (t2, AC 9–18)

- **Signature:** `monthly_report(transactions, month, base="ILS", top=None, rates=None)`. When `rates` is `None`, `RATES` is used.
- **`RATES`:** `types.MappingProxyType({"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")})`.
- **Argument checks:** each raises `ValueError`, never `LedgerError`.
  - `validate_month(month)` requires a `str` that fully matches `[0-9]{4}-(0[1-9]|1[0-2])`.
  - `base` must be in `rates`.
  - `top` must be `None` or at least 1.
  - A transaction whose currency has no rate is not checked; a plain `KeyError` surfaces.
- **Month selection:** a transaction counts when `f"{t.date.year:04d}-{t.date.month:02d}" == month`.
- **Conversion:** `amount * rates[currency] / rates[base]`, under the default Decimal context (28 digits).
- **Sums:** income is the sum of the positive converted amounts and expense the sum of the negative ones. Net, and each category's total and count, are summed separately.
- **Rounding:** each figure is quantized once, on its own: `exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)` (AC 11).
  - A rounded zero is passed through `copy_abs()`. The reason: a category whose exact sum is a fraction of a cent below zero would otherwise print `-0.00`.
- **Category order:** the sort key is `(-abs(total), name)`, where `total` is the rounded `CategoryTotal.total`. Then `[:top]` is applied.
  - So two categories that differ by less than a cent after rounding sort by name.
  - The story says "absolute total" without saying whether it means the exact or the rounded figure. This plan reads it as the rounded one, the figure the report shows (AC 9, 14).
- **Coverage of totals:** `count`, `income`, `expense` and `net` always cover the whole month, whatever `top` is.
- **Data classes:** `CategoryTotal(name, total, count)` and `MonthlyReport(month, base, count, income, expense, net, categories: list)` are frozen dataclasses.
- **`to_dict()`:** emits amounts as `str(Decimal)` and categories as `{"name", "total", "count"}` (AC 15, 20).

### CLI rules (t3, AC 19–25)

- **Parser:** `argparse.ArgumentParser(prog="python -m ledger")`, with required subparsers (`dest="command"`). The `report` subcommand takes:
  - `FILE`, a positional argument.
  - `--month`, required. Its type function calls `validate_month` and raises `argparse.ArgumentTypeError` on failure.
  - `--base`, with `choices=["ILS", "USD", "EUR"]` and default `ILS`.
  - `--top`, whose type function requires an int ≥ 1.
  - `--json`, a flag.
- **Usage errors:** argparse prints them to stderr and exits 2.
  - An `OSError` or `UnicodeDecodeError` from opening or reading FILE goes to `parser.error(f"cannot read {FILE}: {e}")`, which exits 2.
  - This counts a non-UTF-8 file as "a FILE that cannot be opened" (AC 22) instead of letting a traceback escape.
- **Data errors:** a `LedgerError` writes `error: {FILE}:{e.line}: {e.reason}\n` to stderr and returns 3. FILE is the path exactly as typed (AC 23).
- **Text output:** six lines, `month:`, `base:`, `transactions:`, `income:`, `expense:` and `net:`, then one 7th line:
  - With categories, the 7th line is `categories:`, followed by `  {name}: {total} ({count})` for each category (AC 19).
  - With no categories, the 7th line is `categories: none` instead, and nothing follows it (AC 21).
- **JSON output:** `json.dumps(report.to_dict())` plus a newline, on a single line.
- **Writing:** the output is built in full, written once, and the command returns 0.

## Fixtures (`tests/fixtures/ledger/`)

- **`sample.csv`** uses LF line endings and plain ASCII. Its header is `id,date,amount,currency,category,memo`, followed by:
  ```
  t001,2026-02-27,-99.99,ILS,groceries,corner shop
  t002,2026-03-01,12000.00,ILS,salary,March salary
  t003,2026-03-02,-1500.00,ILS,rent,March rent
  t004,2026-03-05,-460.25,ILS,groceries,supermarket
  t005,2026-03-10,250.00,USD,freelance,logo design
  t006,2026-03-14,-111.00,EUR,software,annual licence
  t007,2026-03-18,-300.25,ILS,groceries,market
  t008,2026-03-31,-321.00,ILS,travel,train pass
  t009,2026-04-01,-1500.00,ILS,rent,April rent
  ```
  Checked by hand against the story:

  | Report | Expected figures | Story |
  |---|---|---|
  | March, ILS | income 12925.00, expense -3025.50, net 9899.50; categories in the AC 9 order | AC 9 |
  | March, USD | salary 3243.24, freelance 250.00, income 3493.24, expense -817.70, net 2675.54 | AC 10, AC 20 |
  | February | groceries -99.99 | AC 16 |
- **`bom_blank.csv`** begins with the bytes `EF BB BF`, then:
  - the header,
  - a blank line,
  - a whitespace-only line,
  - a row with an empty memo,
  - another blank line,
  - a row whose memo is `"lunch, with team"`.

  It parses to two transactions (AC 3).
- **`empty.csv`** is zero bytes (AC 7).
- **`bad_amount.csv`** has the header, a valid row on line 2, and amount `-2.505` on line 3 (AC 23).
- **Byte-exactness:** the BOM and zero-byte fixtures are written with `pathlib.Path.write_bytes`, then checked with `xxd` and `wc -c`.

## Ordered implementation steps

### 1. t1: model and parser

Create `src/ledger/__init__.py`, `model.py` and `parser.py`, the four fixtures, and `tests/test_ledger_parser.py`. The tests cover:
- **AC 1:** nine values in file order, each field's type, `Decimal("12000.00")`, and that the dataclass is frozen.
- **AC 2:** a reordered header, stripped fields, and an extra column.
- **AC 3:** the BOM and blank-line fixture.
- **AC 4:** a header with no data rows, read through `io.StringIO` and through a file in `tmp_path`.
- **AC 5:** one parametrised case per reason, asserting `.line`, `.reason` and `str(e)`. This includes `NaN` and `Infinity`, line numbers with blank lines counted, and stopping at the first bad row.
- **AC 6:** a duplicate id with a blank line between, reported at line 4.
- **AC 7:** missing columns, and `empty.csv`.
- **AC 8:** `parse_lines(StringIO(text))` equals `parse_csv(path)` for the same text without a BOM.

Then run `pip install -e ".[test]"` again before `pytest`. It costs nothing, it makes sure the local editable install sees the new package, and CI installs from scratch anyway. Layer: `package-api`.

### 2. t2: report

Create `src/ledger/report.py`, export it from `__init__`, and add `tests/test_ledger_report.py`. The tests cover:
- **AC 9:** March in ILS: the exact figures and the category list.
- **AC 10:** USD as base, and the values in `RATES`.
- **AC 11:** 0.05 ILS converted to EUR gives 0.01 for one transaction and 0.04 for three.
- **AC 12:** `str` of a figure always shows two decimal places.
- **AC 13:** `top=2`, a `top` larger than the number of categories, and `None`.
- **AC 14:** a tie is broken by name.
- **AC 15:** an empty month, including `to_dict()` equality.
- **AC 16:** February.
- **AC 17:** custom rates.
- **AC 18:** bad months, a bad base and `top=0` each raise `ValueError`, not `LedgerError`.

Layer: `package-api`.

### 3. t3: command line

Create `src/ledger/cli.py`, `src/ledger/__main__.py` and `tests/test_ledger_cli.py`. Every test runs `subprocess.run([sys.executable, "-m", "ledger", ...], cwd=REPO_ROOT, capture_output=True, text=True, timeout=30)` and does no `sys.path` manipulation (AC 25). The tests cover:
- **AC 19:** stdout is exactly the 13 lines, and stderr is `""`.
- **AC 20:** `json.loads(stdout)` equals the expected object.
- **AC 21:** stdout ends with exactly the four lines `income: 0.00`, `expense: 0.00`, `net: 0.00` and `categories: none`, and `categories:` appears nowhere else.
- **AC 22:** a parametrised test over:
  - no subcommand,
  - missing `--month`,
  - `--month 2026-13`,
  - `--top 0`,
  - `--base GBP`,
  - a missing file.

  Each case exits 2, prints nothing on stdout and writes something to stderr.
- **AC 23:** the exact stderr for `tests/fixtures/ledger/bad_amount.csv`, exit 3, and empty stdout.
- **AC 24:** `--help` exits 0, and `--month` appears in its stdout.

Layer: `package-api`.

### 4. Gate and scope check

Run `pip install -e ".[test]" && pytest` from the repository root. Every test must pass, including the ones that already exist. Then run `git diff --stat main...HEAD`. Outside the platform's `stories/ELCODE-1/` record, it must list only new files under `src/ledger/`, `tests/test_ledger_*.py` and `tests/fixtures/ledger/`, with no existing file modified.

## Work-item mapping

| Step | Work item | ACs |
|---|---|---|
| 1 | t1, model and CSV parsing (R1, R2) | 1–8 |
| 2 | t2, monthly report (R3, R4) | 9–18 |
| 3 | t3, command line (R5) | 19–25 |
| 4 | all | gate and scope check |

## Readings where the story is silent (for the reviewer)

- **Category order:** "absolute total" is read as the rounded total that is displayed.
- **Amount syntax:** the accepted form is `-?digits[.digits]`. A leading `+`, `.5`, `5.`, exponents and `_` separators count as "not a number". "More than 2 decimal places" is judged on the text, so `1.500` is rejected.
- **Row check order:** field count, id, date, amount, currency, category, duplicate.
- **Non-UTF-8 FILE:** exits 2 through the "cannot read" path, the same as a FILE that cannot be opened.
- **`-0.00` is never printed.** A rounded zero is normalised to `0.00`.
- **RK1 and RK2:** the story cites them but does not define them. This plan claims no coverage for them until they are identified.

## Verification and CI gate

- **Canonical gate:** `pip install -e ".[test]"`, then `pytest`. In CI this is the `test` job on Python 3.12, and the provider run at the exact head is authoritative.
  - Required layer: `package-api`.
  - CI is not changed, and no `CI_FAIL` file is created.
- **Manual smoke checks:**
  - `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` prints the 13 lines of AC 19.
  - The same command with `--base USD --top 1 --json` prints the AC 20 object.
  - `python -m ledger report tests/fixtures/ledger/bad_amount.csv --month 2026-03; echo $?` prints the error and then `3`.
- **Done means:**
  - all 25 ACs are covered by passing tests,
  - the whole suite is green,
  - the product diff contains only new files.
