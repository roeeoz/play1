# ERECHK-1 — Monthly expense report from a CSV ledger (plan)

## Context

Developers who keep a ledger as a CSV file want `python -m ledger report` to total one month
by category in a base currency. It must be deterministic (Decimal end to end, one
`ROUND_HALF_EVEN` rounding after summing). A bad row must be reported by its physical line
number instead of producing a wrong total. The story adds a new **stdlib-only** package
`ledger` under `src/` with tests under `tests/`, in three dependent work items: t1 parser,
t2 report, t3 CLI. **No existing file changes.**

Repo facts that shape the plan (roeeoz/play1, branch `halo/feat/erechk-1-20261208-155449`):
- `pyproject.toml` already discovers every package under `src/`
  (`[tool.setuptools.packages.find] where = ["src"]`), so `src/ledger/` ships without
  editing the manifest. No console-script entry is needed: the entry point is `python -m ledger`.
- `.factory/testing.md`: the only gate is `pip install -e ".[test]" && pytest` (CI on Python
  3.12, `requires-python >=3.10`). There's no linter or formatter. Tests import only the
  installed package: no `conftest.py` and no `sys.path` changes. Keep it that way.
- Existing CLI style to follow: `src/testbed_utils/numsummary.py` (argparse, module
  docstring, `from __future__ import annotations`, small pure helpers, `main()`).
- The subprocess test style follows `tests/test_qa_20261109_s1_a.py`: a `REPO_ROOT`
  constant and a `run(args)` helper calling `subprocess.run(..., capture_output=True,
  text=True, timeout=...)`.
- The `.factory/plugins/claims-dev` glossary covers invoices and claims code. It does not
  apply to this ledger package.

## Files (all new)

```
src/ledger/__init__.py      # public API re-exports + __all__
src/ledger/__main__.py      # `from ledger.cli import main; sys.exit(main())`
src/ledger/model.py         # Transaction, LedgerError, CURRENCIES, COLUMNS
src/ledger/parser.py        # parse_lines, parse_csv
src/ledger/report.py        # RATES, CategoryTotal, MonthlyReport, monthly_report
src/ledger/cli.py           # argparse, text/JSON rendering, exit codes
tests/test_ledger_parser.py # t1
tests/test_ledger_report.py # t2
tests/test_ledger_cli.py    # t3 (subprocess only)
tests/fixtures/ledger/sample.csv
tests/fixtures/ledger/bom_blank.csv
tests/fixtures/ledger/empty.csv       # zero bytes
tests/fixtures/ledger/bad_amount.csv
stories/ERECHK-1/implementation-log.md  # platform requirement, not the story (see below)
```

The implementation log is not asked for by the story. The platform's build step keeps it in
the plan folder next to `plan.md`. It is new in this story's folder, not package code.

Commit order: t1 → t2 → t3. Each commit carries its own tests and has `ERECHK-1` in the message.

## t1 — model and parser (R1, R2; AC 1–8)

**model.py**
- `COLUMNS = ("id", "date", "amount", "currency", "category", "memo")` (canonical order).
- `CURRENCIES = frozenset({"ILS", "USD", "EUR"})`.
- `@dataclass(frozen=True) class Transaction: id: str; date: datetime.date; amount: Decimal; currency: str; category: str; memo: str`.
- `class LedgerError(Exception)`: `__init__(self, line: int, reason: str)` stores `.line` and
  `.reason` and calls `super().__init__(line, reason)`. `__str__` returns `f"line {line}: {reason}"`.

**parser.py**
- `parse_csv(path)`: `open(path, encoding="utf-8-sig", newline="")`, then `return parse_lines(f)`
  inside the `with` block. The result is a list, so the file is fully read before it closes.
- `parse_lines(lines) -> list[Transaction]`, built on `csv.reader(lines)`:
  - **Physical line numbers**: keep `prev_end = 0`. For each record, `start = prev_end + 1`
    and then `prev_end = reader.line_num`. The record's line is `start`. This counts blank
    lines and stays correct for a quoted memo that spans lines (the record's first line is reported).
  - **Blank row** = `row == []`, or a single field that is empty after stripping
    (this covers whitespace-only lines). Blank rows are skipped everywhere.
  - **Header** = the first physical record, always line 1. If there is none (empty file) or it
    is blank, raise `LedgerError(1, "missing header")`.
    Strip each name. Also strip a leading `"﻿"` from the first name, so a `StringIO`
    holding a BOM behaves like `parse_csv` (AC 8). Map each name to its first index.
    If any `COLUMNS` are missing, raise `LedgerError(1, "missing column(s): " + ", ".join(missing in canonical order))`.
    Extra columns are ignored.
  - **Per row**, checks in this order (the first failure raises, so parsing stops):
    1. `len(row) != len(header)` → `expected {len(header)} fields, got {len(row)}`
    2. Strip every field and pick the six by name.
    3. `id == ""` → `empty id`. If the id was already seen →
       `duplicate id '{id}' (first seen on line {n})`.
    4. Date must match `^[0-9]{4}-[0-9]{2}-[0-9]{2}$`, else `date '{s}' is not YYYY-MM-DD`.
       Then `date(int, int, int)`; a `ValueError` → `date '{s}' is not a calendar date`.
    5. Amount must match `^[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)$`, else `amount '{s}' is not a number`.
       This regex rejects `NaN`, `Infinity`, `1e3`, `1_000` and the empty string, which
       `Decimal()` alone would accept. Then `d = Decimal(s)`. If `-d.as_tuple().exponent > 2`
       → `amount '{s}' has more than 2 decimal places`. If `d == 0` → `amount must not be zero`.
       `Decimal(s)` keeps the text's scale, so `12000.00` stays `Decimal("12000.00")`.
    6. `currency not in CURRENCIES` (case-sensitive) → `unknown currency '{s}'`.
    7. `category == ""` → `empty category`. The memo may be empty.
  - Record `seen[id] = line` and append the `Transaction`.
  - **Malformed CSV**: `csv.reader` can raise `csv.Error` on text it cannot tokenize (for example
    "line contains NUL" on Python 3.10). Catch it around the reader and raise
    `LedgerError(start, f"malformed CSV: {exc}")`, so it is reported like any bad row (AC 5).
    The reason's wording is ours; the story names none.

**Fixtures**
- `sample.csv`, nine rows, ids t001–t009 in file order. I've checked that these values
  give the exact figures in AC 9, 10, 16 and 20:

  | id | date | amount | cur | category |
  |---|---|---|---|---|
  | t001 | 2026-02-27 | -99.99 | ILS | groceries |
  | t002 | 2026-03-01 | 12000.00 | ILS | salary |
  | t003 | 2026-03-02 | -1500.00 | ILS | rent |
  | t004 | 2026-03-05 | -310.50 | ILS | groceries |
  | t005 | 2026-03-10 | 250.00 | USD | freelance |
  | t006 | 2026-03-12 | -120.00 | USD | software |
  | t007 | 2026-03-18 | -450.00 | ILS | groceries |
  | t008 | 2026-03-25 | -80.25 | EUR | travel |
  | t009 | 2026-04-01 | -1500.00 | ILS | rent |

  Each row has a short memo.
- `bom_blank.csv`: a UTF-8 BOM, the header, then blank and whitespace-only lines around two
  rows. One row has an empty memo; the other has `"coffee, beans"` quoted.
- `empty.csv`: zero bytes. Write it as such; git tracks empty files.
- `bad_amount.csv`: the header, one valid row on line 2, and `-2.505` as the amount on line 3.

**tests/test_ledger_parser.py**: one test (or a parametrized case) per AC 1–8 clause.
- Every Scenario 5 reason is checked through `parse_lines(io.StringIO(...))`, asserting
  `.line`, `.reason` and `str(err)`.
- A case shows that parsing stops at the first bad row: a later bad row isn't reported.
- The duplicate-id case puts a blank line between the two rows.
- The header-only case returns `[]`. A missing-columns header gives the exact canonical message.
- The extra-column and shuffled-header cases are covered.
- `parse_lines` and `parse_csv` give equal results on the same text.

## t2 — monthly report (R3, R4; AC 9–18)

**report.py**
- `RATES = {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}`, a plain dict.
- `@dataclass(frozen=True) class CategoryTotal: name: str; total: Decimal; count: int`.
- `@dataclass(frozen=True) class MonthlyReport: month, base, count, income, expense, net, categories: list[CategoryTotal]`,
  plus `to_dict()`. It returns `month`, `base` and `count`, money as `str` and categories as
  a list of `{"name", "total": str, "count"}`. The key order follows AC 15.
- `monthly_report(transactions, month, base="ILS", *, top=None, rates=RATES)`:
  - Validation raises `ValueError`, never `LedgerError`:
    - `month` must fully match `^[0-9]{4}-(0[1-9]|1[0-2])$`.
    - `base` must be in `rates`.
    - `top` is `None` or ≥ 1.
    No other argument checks.
  - Filter to `t.date.year == y and t.date.month == m`.
  - `converted = t.amount * rates[t.currency] / rates[base]` in the default Decimal context,
    kept at full precision. Rate values are used as given (Decimals per AC 17).
  - Sum the exact values:
    - `income`: positive converted amounts.
    - `expense`: negative converted amounts.
    - `net`: all converted amounts.
    - Per category: total and count.
  - `_money(x)`: `x.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)`, nothing else. Sums start
    from `Decimal("0")`, so an empty month gives `0.00`. A tiny negative sum (e.g. -0.01 ILS
    reported in EUR) quantizes to `-0.00`, exactly as the story's rule gives; see the open
    question at the end. Each figure is rounded once,
    on its own, so they may not add up exactly (AC 11).
  - Order categories by `(-abs(rounded total), name)`, so ties go by name ascending (AC 14).
    Then slice `[:top]` when `top` is set. `count`, `income`, `expense` and `net` still
    cover the whole month (AC 13).

**tests/test_ledger_report.py** covers AC 9–18.
- The sample data comes from `parse_csv` on the fixture (path from `Path(__file__).parent`).
- The synthetic cases build `Transaction(...)` values directly.
- Assertions:
  - Exact `Decimal` values.
  - The `str()` forms from AC 12.
  - The AC 15 `to_dict()` equality.
  - The AC 11 single (0.01) and triple (0.04) cases.
  - The `ValueError` parametrization over the six bad months, an unknown base, and `top=0` / `top=-1`.
  - A guard that each AC 18 case is not a `LedgerError`.

## t3 — command line (R5; AC 19–25)

**cli.py**: `main(argv=None) -> int`
- argparse with `prog="ledger"` and `add_subparsers(dest="command", required=True)`.
  With no subcommand, argparse exits 2.
- The `report` subparser takes:
  - `FILE` (positional).
  - `--month` (required, help text present).
    `type=_month`, which raises `argparse.ArgumentTypeError` on a bad value, using the same regex as report.py.
  - `--base`, with `choices=sorted(RATES)` and default `ILS`.
  - `--top`, with `type=_positive_int` (≥ 1).
  - `--json` (`store_true`).
  All of these exit 2 on bad input and print nothing on stdout.
- To open and parse, call `parse_csv(args.file)`.
  - `OSError` → `parser.error(f"cannot open '{file}': {exc.strerror or exc}")`, exit 2.
  - `UnicodeDecodeError` (a `ValueError`, with no `strerror`) is caught separately →
    `parser.error(f"cannot read '{file}': not valid UTF-8")`, exit 2. This is an addition:
    the story is silent on undecodable files, and without it the process ends in a traceback.
    A CLI test covers it (a file with invalid UTF-8 bytes written to `tmp_path`).
  - `LedgerError` → write `f"error: {args.file}:{e.line}: {e.reason}\n"` to stderr and return 3.
    `args.file` is the path as typed (AC 23).
- Build the report, then print:
  - With `--json`: `json.dumps(report.to_dict())`.
  - Otherwise, `format_text(report)` gives these lines:
    - `month: …`, `base: …`, `transactions: N`, `income: …`, `expense: …`, `net: …`.
    - Then `categories:` followed by `  {name}: {total} ({count})` per category,
      or `categories: none` when the list is empty (AC 21).
  - Return 0.
- `__main__.py`: `raise SystemExit(main())`.

**tests/test_ledger_cli.py** (AC 25) only uses `subprocess.run([sys.executable, "-m", "ledger", *args], cwd=REPO_ROOT, ...)`.
There's no `sys.path` change; `src/` isn't on the path, so the installed package is used. Tests:
- AC 19: exact stdout of the 13 lines, empty stderr, exit 0.
- AC 20: `json.loads(stdout) == {...}`.
- AC 21: the stdout ending.
- AC 22: each case is parametrized and checks exit 2, empty stdout and non-empty stderr.
  The cases are: no subcommand, missing `--month`, `2026-13`, `--top 0`, `--base GBP`,
  and a missing file.
- AC 23: stderr exactly `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places\n`,
  exit 3 and empty stdout.
- AC 24: `report --help` exits 0 and `--month` appears in stdout.

## Decisions not fixed by the story (for the reviewer)

- **Order of row checks**: field count → id → duplicate → date → amount → currency → category.
  When a row has several faults, only the first is reported.
- **Amount syntax**: plain decimal text only. Exponents and underscores are rejected as
  "not a number". The decimal-places rule is checked on the text, so `1.500` is rejected.
- **"Expected N fields"**: N is the header's field count. It equals 6 when the header has only the six columns.
- **The header is the first physical line.** A blank first line is `missing header` at line 1.
- **A file that can't be decoded as UTF-8** exits 2 with a message (addition; the story is silent).
- **Malformed CSV** (`csv.Error`) becomes a `LedgerError` at the record's line → exit 3 (addition).
- **Ties and top-N** use the rounded category totals.
- **Negative zero is not normalized (open question)**: a figure whose exact sum is negative
  but rounds to zero prints `-0.00`, as plain quantization gives.
- **No README or pyproject change**: the story says existing files stay untouched.

## Verification

```
pip install -q -e ".[test]"     # re-run so the new `ledger` package is importable
pytest                          # whole suite, incl. tests/test_ledger_*.py
python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03
python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03 --base USD --top 1 --json
python -m ledger report tests/fixtures/ledger/bad_amount.csv --month 2026-03; echo $?   # 3
```

Also run the suite on 3.10 if it's available (the minimum version); nothing 3.11-only is used.
