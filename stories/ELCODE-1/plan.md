# ELCODE-1 — Monthly expense report from a CSV ledger (`python -m ledger report`)

## Context
Developers who keep a ledger as a CSV file want a deterministic monthly summary from the terminal: income, expense, net and the largest categories for one month, in a base currency (ILS/USD/EUR, fixed rates). A bad row must be reported by its physical line number, never turned into a wrong total. The story adds a new stdlib-only package `ledger` under `src/` plus tests under `tests/`, in three dependent work items: t1 model + CSV parser, t2 monthly report, t3 command line. Traces: R1–R5, steps 1–8, RK1, RK2.

Repo facts (checked): `pyproject.toml` uses `[tool.setuptools.packages.find] where = ["src"]` with no include filter, so `src/ledger/` is picked up without editing it; pytest `testpaths = ["tests"]`; no `conftest.py`, no `sys.path` tricks; gate per `.factory/testing.md` is `pip install -e ".[test]" && pytest` (CI on Python 3.12, `requires-python >=3.10`). No linter/formatter is configured. `src/ledger/` and `tests/test_ledger_*.py` do not exist yet. **No existing file is modified** (no pyproject, README or CI edits; no console-script entry — `python -m ledger` is the entry point).

## Files to add (branch `halo/feat/elcode-1-20261201-113310`)
```
src/ledger/__init__.py      re-exports: Transaction, LedgerError, parse_lines, parse_csv,
                            RATES, CategoryTotal, MonthlyReport, monthly_report
src/ledger/model.py         t1: Transaction, LedgerError, CURRENCIES, parse_lines, parse_csv
src/ledger/report.py        t2: RATES, CategoryTotal, MonthlyReport, monthly_report
src/ledger/cli.py           t3: main(argv=None) -> int
src/ledger/__main__.py      t3: `raise SystemExit(main())`
tests/test_ledger_parse.py  t1 (scenarios 1–8)
tests/test_ledger_report.py t2 (scenarios 9–18)
tests/test_ledger_cli.py    t3 (scenarios 19–25, subprocess only)
tests/fixtures/ledger/sample.csv, bom_blank.csv, empty.csv, bad_amount.csv
```
One commit per work item (t1, t2, t3), messages prefixed `ELCODE-1`. Stdlib only (`csv`, `decimal`, `dataclasses`, `datetime`, `re`, `argparse`, `json`).

## t1 — model and parser (`src/ledger/model.py`)
- `CURRENCIES = ("ILS", "USD", "EUR")`; `COLUMNS = ("id", "date", "amount", "currency", "category", "memo")` (canonical order).
- `@dataclass(frozen=True) class Transaction: id: str; date: datetime.date; amount: Decimal; currency: str; category: str; memo: str`.
- `class LedgerError(Exception)`: `__init__(self, line: int, reason: str)` stores `.line`, `.reason`, calls `super().__init__(f"line {line}: {reason}")` so `str(e) == "line {line}: {reason}"`.
- `parse_csv(path)`: `open(path, encoding="utf-8-sig", newline="")` → `return parse_lines(f)`.
- `parse_lines(lines)`: `reader = csv.reader(lines)`; iterate manually, tracking `start = previous reader.line_num + 1` as the row's physical line (header = line 1, blank lines count; a quoted multi-line memo is reported on the line it starts).
  - **Blank row** = `row == []` or (`len(row) == 1` and `row[0].strip() == ""`) → skipped (covers blank and whitespace-only lines).
  - **Header** = first non-blank row. None → `LedgerError(1, "missing header")`. Strip each name; also strip a leading `﻿` from the first name, so `parse_lines` matches `parse_csv` even when given BOM-carrying text. Map name → first index. Missing required names → `LedgerError(header_line, "missing column(s): " + ", ".join(missing in COLUMNS order))`. Extra columns are ignored.
  - **Each data row**, checks in this order, stopping at the first failure:
    1. `len(row) != len(header)` → `expected {len(header)} fields, got {len(row)}`
    2. fields stripped; `id == ""` → `empty id`
    3. id seen before → `duplicate id '{id}' (first seen on line {first})` (dict id → first line)
    4. date: `re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s)` else `date '{s}' is not YYYY-MM-DD`; then `datetime.date(int, int, int)` → `ValueError` → `date '{s}' is not a calendar date` (no `date.fromisoformat`, which accepts other forms on 3.11+)
    5. amount: `re.fullmatch(r"[+-]?[0-9]+(\.[0-9]+)?", s)` else `amount '{s}' is not a number` (rejects NaN, Infinity, exponents, `1_000` that `Decimal()` would accept); fractional part longer than 2 → `amount '{s}' has more than 2 decimal places`; `Decimal(s) == 0` → `amount must not be zero`. Keep `Decimal(s)` as is (`12000.00` stays `Decimal("12000.00")`).
    6. currency not in `CURRENCIES` (case-sensitive) → `unknown currency '{s}'`
    7. `category == ""` → `empty category`
    8. memo kept, possibly `""`.
  - Returns `list[Transaction]` in file order; header-only → `[]`.

## t2 — report (`src/ledger/report.py`)
- `RATES = {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}` (ILS per unit).
- `@dataclass(frozen=True) class CategoryTotal: name: str; total: Decimal; count: int`.
- `@dataclass(frozen=True) class MonthlyReport: month, base, count, income, expense, net, categories: list[CategoryTotal]`; `to_dict()` → `{"month", "base", "count", "income": str, "expense": str, "net": str, "categories": [{"name", "total": str, "count"}]}` (key order as in scenario 15).
- `monthly_report(transactions, month, base="ILS", top=None, rates=RATES)`:
  - Argument checks (all `ValueError`, never `LedgerError`): `month` must `re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", month)` (non-str also ValueError); `base not in rates`; `top is not None and top < 1`; a transaction currency missing from `rates` → ValueError.
  - Inside `decimal.localcontext()` with `prec=28, rounding=ROUND_HALF_EVEN` (independent of the caller's global context): select `t.date.year == y and t.date.month == m`; `converted = t.amount * rates[t.currency] / rates[base]` at full precision.
  - Exact sums: income = sum of positive converted, expense = sum of negative, net = sum of all, per-category sum and count. Each figure rounded **once**, independently: `_money(x) = x.quantize(Decimal("0.01"), ROUND_HALF_EVEN)`, with a zero result normalised to `Decimal("0.00")` (no `-0.00`). Sums start at `Decimal("0")`, so an empty month gives `0.00`.
  - Order categories by `(-abs(rounded total), name)`; slice `[:top]` when `top` is set. `count` = number of the month's transactions (not affected by `top`).
- Checked against the planned sample with a scratch script: ILS → 12925.00 / -3025.50 / 9899.50; USD → 3493.24 / -817.70 / 2675.54, salary 3243.24, freelance 250.00; 0.05 ILS in EUR → 0.01, three of them → 0.04.

## t3 — command line (`src/ledger/cli.py`, `__main__.py`)
- `argparse.ArgumentParser(prog="ledger")`, subparsers `dest="command", required=True` (no subcommand → exit 2).
- `report` subcommand: positional `FILE`; `--month` required, `type=` validator using the same regex (bad → `argparse.ArgumentTypeError` → exit 2), help text mentions `YYYY-MM`; `--base` `choices=["ILS","USD","EUR"]`, default `ILS`; `--top` `type=` positive int (`< 1` or non-int → exit 2); `--json` flag. `--help` → stdout, exit 0 (argparse default).
- Run: `parse_csv(args.file)` then `monthly_report(...)`.
  - `OSError` on open/read (missing file, directory, permission) → `parser.exit(2, f"ledger report: error: cannot open {FILE}: {e.strerror}\n")` — stderr only, stdout empty.
  - `LedgerError e` → `sys.stderr.write(f"error: {FILE}:{e.line}: {e.reason}\n")`, return 3. `FILE` is the argument exactly as given.
  - `UnicodeDecodeError` (not UTF-8) → `error: {FILE}: not UTF-8 text`, exit 3 (decision: it is a data problem; not in the ACs).
- Output: `--json` → `json.dumps(report.to_dict())` + newline. Text → lines `month: …`, `base: …`, `transactions: {count}`, `income: …`, `expense: …`, `net: …`, then `categories:` followed by `  {name}: {total} ({count})` per category, or the single line `categories: none` when empty. Exit 0.
- Write output only after the report is fully built, so error paths leave stdout empty.

## Fixtures (`tests/fixtures/ledger/`)
`sample.csv` (header + 9 rows, verified figures above):
```
id,date,amount,currency,category,memo
t001,2026-02-27,-99.99,ILS,groceries,end of February shop
t002,2026-03-01,12000.00,ILS,salary,March salary
t003,2026-03-02,-1500.00,ILS,rent,March rent
t004,2026-03-05,-412.30,ILS,groceries,supermarket
t005,2026-03-09,250.00,USD,freelance,"invoice 17, logo work"
t006,2026-03-12,-120.00,USD,software,annual licence
t007,2026-03-18,-348.20,ILS,groceries,market
t008,2026-03-25,-80.25,EUR,travel,train pass
t009,2026-04-01,-1500.00,ILS,rent,April rent
```
`bom_blank.csv`: bytes start `EF BB BF`; header; a whitespace-only line; `b1,2026-03-01,-10.00,ILS,food,` (empty memo); an empty line; `b2,2026-03-02,5.00,USD,refund,"coffee, beans"`. Write it with Python bytes (`Path.write_bytes`) so the BOM survives, and check with `head -c 3 | od -An -tx1`.
`empty.csv`: zero bytes. `bad_amount.csv`: header, `t001,2026-03-01,100.00,ILS,salary,`, `t002,2026-03-02,-2.505,ILS,groceries,` (bad amount on line 3).

## Tests
- `test_ledger_parse.py`: sample → 9 frozen `Transaction`s in order, types, `Decimal("12000.00")`, `FrozenInstanceError` on assignment; reordered header + padded fields + extra column (via `io.StringIO`); BOM/blank fixture (2 rows, `""` memo, comma kept); header only → `[]`; one parametrized test per error reason in scenario 5 asserting `.line`, `.reason` and `str(e)` (incl. `NaN`, `Infinity`, `usd`, a row with 5 fields), and that a later bad row is not reached; duplicate id across a blank line (line 4, first seen line 2); missing columns message; `empty.csv` → `(1, "missing header")`; `parse_lines(open(...))` equals `parse_csv(path)`.
- `test_ledger_report.py`: scenarios 9–18 with the exact Decimals (compare `str()` too for scenario 12 and `to_dict()` for 15); ties by name; `rates=` override; parametrized ValueError for each bad month, unknown base, `top=0`; `top` larger than categories.
- `test_ledger_cli.py`: helper `run(*args)` = `subprocess.run([sys.executable, "-m", "ledger", *args], cwd=REPO_ROOT, capture_output=True, text=True)` with `REPO_ROOT = Path(__file__).resolve().parents[1]` and relative fixture paths (no `sys.path`/`PYTHONPATH` changes). Asserts: scenario 19 exact stdout (13 lines) and empty stderr; scenario 20 `json.loads` equality; scenario 21 tail lines; scenario 22 parametrized usage cases → rc 2, stdout `""`, stderr non-empty (missing file case uses a non-existent path); scenario 23 rc 3, stdout `""`, stderr exactly `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places\n`; scenario 24 `--month` in help stdout.

## Decisions and assumptions (for the reviewer)
- Field check order within a row (count → id → duplicate → date → amount → currency → category) is a choice; the ACs fix only the messages.
- Amount syntax is plain decimal (`[+-]digits[.digits]`); `1e3`, `.5`, `1_000` are rejected as "not a number".
- Categories are sorted on the rounded (displayed) total; ties by name.
- A non-UTF-8 file exits 3 with `error: FILE: not UTF-8 text` (not specified by the ACs).
- The platform's `stories/ELCODE-1/` files merge with the code, as in earlier stories (e.g. PLAY2-1); the build neither adds to nor removes them beyond the implementation log.

## Verification
1. `pip install -q -e ".[test]"` — rerun after `src/ledger/` exists (an editable install made earlier may not map a new top-level package).
2. `pytest` — whole suite green (new tests + existing ones), no `CI_FAIL` file.
3. Manual: `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` (13 lines as scenario 19); same with `--base USD --top 1 --json`; `--month 2026-05`; `bad_amount.csv` → `echo $?` = 3; `python -m ledger; echo $?` = 2.
4. `git diff --name-status origin/main...HEAD` shows only `A` entries under `src/ledger/`, `tests/test_ledger_*.py`, `tests/fixtures/ledger/` and `stories/ELCODE-1/`; no `M`/`D`. Record the output in `implementation-log.md`.
5. `grep -rE "^(import|from) " src/ledger` shows stdlib modules only.
