# ELCODE-1 — Monthly expense report from a CSV ledger (`python -m ledger report`)

## Context
The story adds a new stdlib-only package `ledger` to `roeeoz/play1`. It reads a CSV ledger, validates each row and reports on the first bad row by its physical line number. It then totals one month by category in a base currency, using `Decimal` with a single `ROUND_HALF_EVEN` rounding, and prints the result as text or JSON. The work is three dependent work items: t1 parser, t2 report and t3 CLI. Each gets its own module, test file and commit.

Repo facts this plan relies on (read from the checkout at `0556446`):
- `pyproject.toml` uses `[tool.setuptools.packages.find] where = ["src"]` and pytest `testpaths = ["tests"]`. A new `src/ledger/` package is discovered with **no change to `pyproject.toml`**. The story forbids changing existing files, so no console script is added and the entry point is `python -m ledger` only.
- Gate (`.factory/testing.md`, `.github/workflows/ci.yml`): `pip install -e ".[test]"`, then `pytest`, on Python 3.12. There is no linter. The suite has no `conftest.py` and no `sys.path` hacks, and the new tests keep it that way.
- Layout gate (`.factory/plugins/claims-dev/skills/repo-gate`): Python goes under `src/`, tests under `tests/`, and no file may exceed 200 KB. All three rules are met.
- Existing CLIs (`src/testbed_utils/play1_cli.py`, `numsummary.py`) are small `main()` modules. None of their code is reusable here because the domain is new, so only the style is reused: a module docstring and a `main()` that exits with a code.
- No existing file is modified. Only new files are added (listed below).

## Files (all new)
```
src/ledger/__init__.py      re-exports the public API
src/ledger/model.py         t1: Transaction, LedgerError, CURRENCIES, parse_lines, parse_csv
src/ledger/report.py        t2: RATES, CategoryTotal, Report, monthly_report
src/ledger/cli.py           t3: build_parser(), main(argv=None) -> int
src/ledger/__main__.py      raise SystemExit(main())
tests/test_ledger_parse.py  t1
tests/test_ledger_report.py t2
tests/test_ledger_cli.py    t3 (subprocess only)
tests/fixtures/ledger/sample.csv, bom_blank.csv, empty.csv (0 bytes), bad_amount.csv
```
`__init__.py` exports `Transaction, LedgerError, parse_lines, parse_csv, RATES, CategoryTotal, Report, monthly_report`. Tests import from `ledger` (the installed package).

## t1 — model and parser (`model.py`, scenarios 1–8)
- `LedgerError(Exception)`: `__init__(self, line: int, reason: str)` stores `.line` and `.reason` and calls `super().__init__(f"line {line}: {reason}")`, so `str(e) == "line {line}: {reason}"`.
- `@dataclass(frozen=True) class Transaction`: `id: str, date: datetime.date, amount: Decimal, currency: str, category: str, memo: str`.
- `COLUMNS = ("id","date","amount","currency","category","memo")` sets the canonical order. `CURRENCIES = ("ILS","USD","EUR")`.
- `parse_csv(path)`: `open(path, encoding="utf-8-sig", newline="")` and `return parse_lines(f)`.
- `parse_lines(lines)`:
  - Wraps `lines` in `csv.reader`. BOM removal is left to `parse_csv`'s `utf-8-sig` encoding; `parse_lines` does no BOM handling of its own.
  - Line numbers: a record's line is `previous reader.line_num + 1`. This is the physical line where the record starts, and it stays correct when a quoted memo spans lines. Blank lines are yielded by `csv` as `[]` and so count.
  - Header: the first record. If there is none, or it is blank, raise `LedgerError(1, "missing header")`. Header names are stripped and mapped by name (first occurrence). If any of `COLUMNS` is missing, raise `LedgerError(1, "missing column(s): " + ", ".join(missing in canonical order))`. Extra columns are ignored.
  - Blank row: `[]`, or a single field that is empty after `strip()`. It is skipped. A row like `,,,,,` is **not** blank, and it fails as `empty id`.
  - Per row, every field is `strip()`ped and checks stop at the first failure, in this order:
    1. `len(row) != len(header)` gives `expected {len(header)} fields, got {len(row)}`.
    2. Empty id gives `empty id`.
    3. Date: if `re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")` fails, the reason is `date '{t}' is not YYYY-MM-DD`. Then `date(int,int,int)` raising `ValueError` gives `date '{t}' is not a calendar date`.
    4. Amount: if `re.fullmatch(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)")` fails, the reason is `amount '{t}' is not a number`. This rejects `abc`, `NaN`, `Infinity`, `1e3` and `1_000`. Then `Decimal(t)`. If `exponent < -2`, the reason is `amount '{t}' has more than 2 decimal places`. This is textual, so `1.500` is rejected. If the value `== 0`, the reason is `amount must not be zero` (this includes `-0.00`).
    5. Currency `not in CURRENCIES` (case-sensitive) gives `unknown currency '{t}'`.
    6. Empty category gives `empty category`.
    7. An id already seen gives `duplicate id '{id}' (first seen on line {n})`. A `dict` maps each id to its line.
  - The `Decimal` is constructed from the stripped text, so `12000.00` stays `Decimal("12000.00")`.
  - `LedgerError` carries only the reasons of scenarios 5–7. `csv.Error` is not caught.
- Tests: `tests/test_ledger_parse.py` covers every scenario 1–8. It uses `io.StringIO` for inline cases. Scenario 5 is a `pytest.mark.parametrize` over each exact reason and line. Scenario 6 has a blank line between the duplicates, so the expected line is 4 and the message reads "first seen on line 2". The tests assert `.line`, `.reason` and `str(e)`.

## t2 — report (`report.py`, scenarios 9–18)
- `RATES = {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}`.
- `@dataclass(frozen=True) CategoryTotal(name: str, total: Decimal, count: int)`.
- `@dataclass(frozen=True) Report(month, base, count, income, expense, net, categories: list[CategoryTotal])`. `to_dict()` returns `{"month","base","count","income","expense","net","categories":[{"name","total","count"}]}` with every amount as `str(...)`, so the dict order matches scenario 15/20.
- `monthly_report(transactions, month, base="ILS", *, rates=RATES, top=None) -> Report`:
  - Validation raises `ValueError` (never `LedgerError`) in exactly the three cases of scenario 18: `month` fails `parse_month` (below); `base not in rates`; `top is not None and top < 1`. Nothing else is validated: a transaction whose currency is missing from a custom `rates` surfaces as the plain `KeyError` of the lookup.
  - `parse_month(text) -> tuple[int, int]` is a module-level function using `re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", text)`; a non-`str` or no match raises `ValueError(f"month {text!r} is not YYYY-MM")`. `monthly_report` and the CLI both call this one function, so they accept exactly the same months.
  - Selection keeps `t.date.year == Y and t.date.month == M`.
  - Inside `decimal.localcontext()` with `prec=50`, each value is `amount * rates[cur] / rates[base]`. This makes the result independent of the caller's context. `income` sums the positive values, `expense` the negative ones, `net` all of them, and each category sums its own values (with a count). Each figure is then quantized separately: `q(x) = x.quantize(Decimal("0.01"), ROUND_HALF_EVEN)`, exactly as scenario 11 says, with no sign adjustment. A negative sum that rounds to zero (e.g. an expense of −0.0025) therefore prints `-0.00`, the literal result of the story's rule. An empty sum starts from `Decimal(0)` and gives `0.00`, as scenario 15 requires.
  - Category order uses the key `(-abs(rounded total), name)`, and the list is then sliced `[:top]`. Totals and `count` always cover the whole month.
- Fixture `tests/fixtures/ledger/sample.csv` has nine rows designed to hit every number in scenarios 9, 10, 16, 19 and 20, and to exercise conversion:

  | id | date | amount | currency | category |
  |---|---|---|---|---|
  | t001 | 2026-02-27 | -99.99 | ILS | groceries |
  | t002 | 2026-03-01 | 12000.00 | ILS | salary |
  | t003 | 2026-03-02 | -1500.00 | ILS | rent |
  | t004 | 2026-03-05 | -420.25 | ILS | groceries |
  | t005 | 2026-03-10 | 250.00 | USD | freelance |
  | t006 | 2026-03-12 | -120.00 | USD | software |
  | t007 | 2026-03-18 | -340.25 | ILS | groceries |
  | t008 | 2026-03-25 | -80.25 | EUR | travel |
  | t009 | 2026-04-01 | -55.00 | ILS | groceries |

  Each row has a short memo; one memo is empty. ILS results: income 12925.00, expense −3025.50, net 9899.50, with the categories exactly as listed in scenario 9. USD results: 12925/3.70 gives 3493.24, 3025.50/3.70 gives 817.70, 9899.50/3.70 gives 2675.54, salary is 3243.24 and freelance is 250.00. These were checked by hand against the story's figures and the builder re-asserts them in the tests.
- Tests: `tests/test_ledger_report.py` covers scenarios 9–18. Scenario 11 checks one and three 0.05 ILS rows in EUR, expecting 0.01 and 0.04. Scenario 14 uses a tie, for example `b` −10 and `a` +10, which sorts as a, b. Scenario 17 passes custom rates. Scenario 18 parametrizes the six bad months plus bad base and `top=0`/`-1`, and asserts the error is not a `LedgerError`.

## t3 — CLI (`cli.py`, `__main__.py`, scenarios 19–25)
- `argparse.ArgumentParser(prog="python -m ledger")` uses `add_subparsers(dest="command", required=True)`, so a missing subcommand exits 2. The `report` subparser takes:
  - positional `FILE`
  - `--month` (required). Its `type` validator calls `report.parse_month` and turns its `ValueError` into `ArgumentTypeError`, so the CLI rejects exactly what `monthly_report` rejects.
  - `--base` with `choices=list(RATES)` (ILS, USD, EUR, in that order) and default `ILS`, so the choices are by construction the keys `monthly_report` accepts.
  - `--top`, a positive-int `type` that rejects values below 1
  - `--json` (`store_true`)

  argparse sends usage errors to stderr with exit 2, and `--help` goes to stdout with exit 0.
- `main(argv=None) -> int` calls `parse_csv(args.FILE)`:
  - `OSError` (missing file, directory, permission) calls `parser.error(f"cannot open {FILE}: {e.strerror}")`, which exits 2. Nothing has been printed to stdout at that point.
  - `LedgerError` writes `error: {FILE}:{e.line}: {e.reason}\n` to stderr and returns 3. FILE is exactly as typed.
  - `UnicodeDecodeError` is not covered by the story (see Departures). It is treated as a file that cannot be read: `parser.error(f"cannot read {FILE}: not valid UTF-8")`, exit 2, in the same stderr style as an unopenable file.

  `monthly_report` is then called with the parsed month, base and top. Its three `ValueError` cases cannot occur: the month went through the same `parse_month`, the base is one of `list(RATES)`, and `--top` is already ≥ 1. A CLI test runs every accepted `--base` value and expects exit 0.
- Output:
  - Text: `month:`, `base:`, `transactions: {count}`, `income:`, `expense:`, `net:`, then `categories:` followed by `  {name}: {total} ({count})` lines. When there are no categories it prints `categories: none`.
  - JSON: `json.dumps(report.to_dict())` plus a newline.
  - Return 0.
- `__main__.py`: `from ledger.cli import main` and `raise SystemExit(main())`.
- `bad_amount.csv` has a header, one valid row on line 2 and `-2.505` on line 3.
- Tests: `tests/test_ledger_cli.py` runs a helper `subprocess.run([sys.executable, "-m", "ledger", *args], cwd=REPO_ROOT, capture_output=True, text=True)`, where `REPO_ROOT = Path(__file__).resolve().parents[1]`. Relative fixture paths are passed exactly as in the story. The tests cover:
  - scenario 19, exact stdout and empty stderr
  - scenario 20, `json.loads` equality
  - scenario 21, the tail lines
  - scenario 22, parametrized over the six usage errors: returncode 2, empty stdout, non-empty stderr
  - scenario 23, exact stderr
  - scenario 24, `--month` in stdout

  There is no `sys.path` manipulation.

## Commits (work branch `halo/feat/elcode-1-20261216-112109`, no push)
1. `ELCODE-1 t1: ledger model and CSV parser`: `model.py`, partial `__init__.py`, parse tests, and the `sample`, `bom_blank` and `empty` fixtures.
2. `ELCODE-1 t2: monthly report`: `report.py`, the `__init__` exports and the report tests.
3. `ELCODE-1 t3: python -m ledger report`: `cli.py`, `__main__.py`, the CLI tests and `bad_amount.csv`.

`empty.csv` must be committed as zero bytes. Fixtures use LF line endings, except that `bom_blank.csv` starts with the bytes `EF BB BF`.

## Departures / decisions beyond the story (for the approver)
- **Strict amount grammar.** Only plain decimals are accepted (`[+-]digits[.digits]`). Scientific notation and `_` separators are rejected as "is not a number", even though `Decimal` would accept them.
- **"More than 2 decimal places" is textual.** `1.500` is rejected, even though its value has two places.
- **Check order inside a row** is: field count, id, date, amount, currency, category, duplicate. The story tests one defect per row, so this order only matters for rows with several defects.
- **Non-UTF-8 file (the one extra error path).** The story doesn't cover it; left uncaught it would be a traceback with exit 1. The plan treats it like an unopenable file: exit 2, nothing on stdout, `… error: cannot read FILE: not valid UTF-8` on stderr, with a test in `test_ledger_cli.py`. Dropping it is a one-line change if the approver prefers the traceback.
- **`-0.00` is kept.** Following scenario 11 literally, a negative sum that rounds to zero prints `-0.00`; the plan does not normalise it.
- **Category ties** are compared on the rounded totals, which are the figures shown.

## Verification
- From the repo root: `pip install -q -e ".[test]" && pytest`. The whole suite must pass, including the existing tests. pytest, pypdf and flask are not installed in the pod yet. If the install fails, the build ends with `environment: …` rather than working around it.
- Manual checks:
  - `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` must match scenario 19 byte for byte.
  - The same command with `--base USD --top 1 --json` must match scenario 20.
  - `python -m ledger report tests/fixtures/ledger/bad_amount.csv --month 2026-03; echo $?` must print the scenario 23 line and `3`.
- `git diff --name-status main...HEAD -- . ':!stories/ELCODE-1'` must list exactly the planned files above, each with status `A`. Separately, `git diff --name-status main...HEAD -- stories/ELCODE-1` must show only `A` entries, because the platform's plan and log are new files, not changes to existing ones. `git status --porcelain` must be clean. Build artifacts are already in `.gitignore`.
