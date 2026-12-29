# Plan — Monthly expense report from a CSV ledger (`python -m ledger report`)

## Context

Developers who keep a ledger as a CSV file want a monthly summary from the terminal, without opening a spreadsheet. The summary shows income, expense, net and categories in a base currency, gives the same result every run, and reports a bad row by its line number instead of printing a wrong total. This story adds a new package, `ledger`, that uses only the standard library. It goes in repository `play1-79db628f23`, in three dependent work items: t1 (parsing), then t2 (report), then t3 (command line).

**Grounding (checked in the repo):**
- `pyproject.toml` has `[tool.setuptools.packages.find] where = ["src"]` and pytest `testpaths = ["tests"]`. `src/ledger/` is found automatically, so **`pyproject.toml` does not change**.
- `.factory/testing.md` sets the gate: `pip install -e ".[test]"` then `pytest` (the CI `test` job, Python 3.12). The suite has no `conftest.py` and no `sys.path` changes, so tests import the installed package.
- The repo has no `CLAUDE.md` or `AGENTS.md`. The layout gate (`.factory/plugins/claims-dev/skills/repo-gate`) requires: source under `src/`, tests under `tests/`, no file over 200 KB. This plan meets all three.
- Existing pattern to follow: `src/testbed_utils/numsummary.py` (an argparse CLI) and `tests/test_play1_cli.py` (runs the CLI with `subprocess` and `sys.executable`).
- No existing file changes. Everything below is new.

## The change (repository `play1-79db628f23`)

### t1 — model and CSV parsing (R1, R2)
| File | What |
|---|---|
| `src/ledger/__init__.py` | Re-exports the public names: `Transaction`, `LedgerError`, `parse_lines`, `parse_csv` (t2 adds `RATES`, `CategoryTotal`, `MonthlyReport`, `monthly_report`). |
| `src/ledger/model.py` | `Transaction`: frozen dataclass with fields `id: str`, `date: datetime.date`, `amount: Decimal`, `currency: str`, `category: str`, `memo: str`. `LedgerError(Exception)`: `__init__(self, line: int, reason: str)`, stores `.line` and `.reason`, and `str()` is `f"line {line}: {reason}"`. `CURRENCIES = ("ILS", "USD", "EUR")`. `COLUMNS = ("id", "date", "amount", "currency", "category", "memo")`, the canonical order. |
| `src/ledger/parser.py` | `parse_lines(lines: Iterable[str]) -> list[Transaction]` and `parse_csv(path) -> list[Transaction]`. `parse_csv` opens the file with `encoding="utf-8-sig", newline=""` and passes it to `parse_lines`. |
| `tests/fixtures/ledger/sample.csv`, `bom_blank.csv`, `empty.csv` (0 bytes), `bad_amount.csv` | Fixtures. Contents below. |
| `tests/test_ledger_parser.py` | Scenarios 1–8. |

**Parsing decisions:**
- Use `csv.reader` over the lines. **Line numbers:** keep `next_line = prev reader.line_num + 1` before reading each record, so a record's line is the physical line it **starts** on. The header is line 1, and blank lines count because the reader returns them as records too.
- A record is **blank** if it is `[]` or every cell is only whitespace. Skip it, before the header as well as after it. If no header is found (empty file, or only blank lines), raise `LedgerError(1, "missing header")`.
- **Header:** strip each name, and also strip a leading `\ufeff` from the first one (so `parse_lines` handles a BOM in a `StringIO` too). Match names case-sensitively. If any required names are missing, raise `missing column(s): a, b` with the names in `COLUMNS` order, always on line 1. Ignore extra columns. If a name appears twice, use its first position.
- **Row checks, in this order** (the first failure is raised): field count `!= len(header)` → `expected {len(header)} fields, got {n}`; empty id → `empty id`; date not matching regex `\d{4}-\d{2}-\d{2}` → `date '…' is not YYYY-MM-DD`; then `date.fromisoformat` fails → `date '…' is not a calendar date`; amount not matching regex `[+-]?\d+(\.\d+)?` → `amount '…' is not a number` (this rejects `NaN`, `Infinity`, `1e3`, `.5` and `1,000`); more than 2 decimal places → `amount '…' has more than 2 decimal places`; `== 0` → `amount must not be zero`; currency not in `CURRENCIES` → `unknown currency '…'`; empty category → `empty category`; id already seen → `duplicate id '…' (first seen on line N)`. Every field is stripped before it is checked. The quoted text in a message is the stripped field. `amount = Decimal(text)`, so `"12000.00"` keeps its exponent.
- Every regex check uses `re.fullmatch` with `re.ASCII` on the stripped text, so trailing characters and non-ASCII digits are rejected.

### t2 — monthly report (R3, R4)
| File | What |
|---|---|
| `src/ledger/report.py` | `RATES = {"ILS": Decimal("1"), "USD": Decimal("3.70"), "EUR": Decimal("4.00")}`. `CategoryTotal(name: str, total: Decimal, count: int)` and `MonthlyReport(month, base, count, income, expense, net, categories: list[CategoryTotal])` are frozen dataclasses. `MonthlyReport.to_dict()` returns the shape in Scenario 15, with amounts as `str()` and categories as `{"name", "total", "count"}`. `monthly_report(transactions, month, base="ILS", top=None, rates=RATES) -> MonthlyReport`. `validate_month(text) -> str` is public because t3 reuses it. |
| `tests/test_ledger_report.py` | Scenarios 9–18. Builds `Transaction` values directly, plus the sample through `parse_csv`. |

**Report decisions:**
- **Validation** runs first and raises `ValueError`, never `LedgerError`. `month` must `re.fullmatch` `\d{4}-(0[1-9]|1[0-2])` with `re.ASCII`, so `2026-031` and `2026-03x` are rejected (the CLI's `--month` uses the same function). `base` must be in `rates`. `top` must be `None` or `>= 1`. If a transaction in the month uses a currency missing from `rates`, raise `ValueError(f"no rate for currency '{c}'")`.
- A transaction is in the month when `t.date.strftime("%Y-%m") == month`. Convert with `t.amount * rates[t.currency] / rates[base]`. Conversion, summing and `quantize` all run inside one `decimal.localcontext()` with `prec=50`, so no step depends on the caller's context.
- Sum the exact values: income is the sum of positive amounts, expense of negative ones, net of all of them, plus each category's total. Then quantize each figure once and independently: `Decimal("0.01")`, `ROUND_HALF_EVEN`. Empty month: every figure is `Decimal("0.00")`. **Negative zero:** a figure that quantizes to `-0.00` (for example -0.01 ILS in base EUR, exact -0.0025) is normalised to `Decimal("0.00")`, so the output never shows `-0.00`.
- **Order:** sort key `(-abs(rounded total), name)`, using the rounded total, so the order matches the figures printed. Apply `top` after sorting. `count` and the totals still cover the whole month.

### t3 — command line (R5)
| File | What |
|---|---|
| `src/ledger/cli.py` | `main(argv: list[str] \| None = None) -> int`. Uses argparse with `prog="ledger"` and a required subparser `report`, which takes positional `FILE`, `--month` (required, `type=` wrapper around `validate_month` that raises `ArgumentTypeError`), `--base` (`choices=list(RATES)`, which is ILS, USD, EUR, so the list cannot drift from the rates; default `ILS`), `--top` (`type=` positive int ≥ 1) and `--json`. |
| `src/ledger/__main__.py` | `from ledger.cli import main` then `raise SystemExit(main())`. |
| `tests/test_ledger_cli.py` | Scenarios 19–25. |

**CLI decisions:**
- `add_subparsers(dest="command", required=True)`, so a missing subcommand gets a clear argparse error.
- **Exit 2 (usage):** argparse errors, plus an `OSError` from `parse_csv` (the only `OSError` the command catches). That one goes through `report_parser.error(f"cannot open '{FILE}': {e.strerror}")`, so the usage line and message go to stderr.
- **Exit 3 (data):** `LedgerError` prints exactly `error: {FILE}:{e.line}: {e.reason}\n` to stderr, where FILE is the argument as typed. A `UnicodeDecodeError` also exits 3, with `error: {FILE}: not valid UTF-8`. It is caught by its own name. No broad `ValueError` handler sits in front of it.
- Nothing is printed to stdout until the report is built, so error paths leave stdout empty.
- **Text output:** 6 lines (`month`, `base`, `transactions`, `income`, `expense`, `net`), then `categories:` followed by `  {name}: {total} ({count})` lines, or `categories: none` when the list is empty. **JSON output:** `json.dumps(report.to_dict(), indent=2)` plus a newline.
- No console script is added to `pyproject.toml`. The story's entry point is `python -m ledger`, and existing files must not change.

## Fixtures

`sample.csv`: header `id,date,amount,currency,category,memo` followed by nine rows. All are ILS unless stated otherwise.

| id | date | amount | cur | category |
|---|---|---|---|---|
| t001 | 2026-02-27 | -99.99 | ILS | groceries |
| t002 | 2026-03-01 | 12000.00 | ILS | salary |
| t003 | 2026-03-02 | -1500.00 | ILS | rent |
| t004 | 2026-03-05 | 250.00 | USD | freelance (= 925.00 ILS) |
| t005 | 2026-03-08 | -460.50 | ILS | groceries |
| t006 | 2026-03-15 | -111.00 | EUR | software (= -444.00 ILS) |
| t007 | 2026-03-20 | -300.00 | ILS | groceries |
| t008 | 2026-03-28 | -321.00 | ILS | travel |
| t009 | 2026-04-01 | -1500.00 | ILS | rent |

These rows reproduce Scenarios 9, 10, 16, 19 and 20. Checked: in USD, income 3493.24, expense -817.70, net 2675.54, salary 3243.24.

`bom_blank.csv`: a BOM, the header, a row with an empty memo, then a blank line and a whitespace-only line, then a row whose memo is `"rent, parking"`. `bad_amount.csv`: the header, one valid row, then line 3 with amount `-2.505`. Commit the fixtures byte-exact, with LF line endings: the BOM must survive, and `empty.csv` must be 0 bytes. The repo has no `.gitattributes` and no `core.autocrlf` setting. Even if a checkout converts to CRLF, the BOM and line numbers stay the same, because files are read with `newline=""`. Small inline cases use `io.StringIO`. The fixtures hold no secrets or real personal data.

## Tests

- `tests/test_ledger_parser.py`: one test per t1 scenario, with every error reason in Scenario 5 parametrized to the exact `reason` and `line`. Each test row has exactly one defect, so the asserted reason does not depend on check order.
- `tests/test_ledger_report.py`: t2 scenarios, including the 0.05 ILS → EUR rounding cases and the `ValueError` parametrization.
- `tests/test_ledger_cli.py`: `subprocess.run([sys.executable, "-m", "ledger", ...], capture_output=True, text=True, cwd=<repo root>)`, where repo root is `Path(__file__).resolve().parents[1]`, so relative FILE paths and the Scenario 23 stderr match. Checks exit codes, exact stdout lines, an empty stdout on errors, and the JSON output parsed with `json.loads`.
- The gate in `.factory/testing.md` runs them all (editable install, then `pytest`).

## Departures from the story / left out

Choices the story leaves open:
- Categories are ordered by their **rounded** total, so the order matches the printed figures. Two exact totals less than half a cent apart are treated as a tie and ordered by name.
- Row checks run in the order listed under t1, not the order the story lists the reasons in. The story sets no precedence.
- A figure that quantizes to `-0.00` is printed as `0.00`.
- Blank lines before the header are skipped. A file holding only blank lines raises `missing header` on line 1.
- Header names are matched case-sensitively. If a header name appears twice, its first position is used.
- `validate_month` is public, because the CLI reuses it. `ledger/__init__.py` re-exports the public names.
- JSON output uses `indent=2`. Scenario 20 only requires that it parses.

Additions beyond the story:

- Adds `UnicodeDecodeError` → exit 3 `error: FILE: not valid UTF-8`. The story doesn't cover a non-UTF-8 file, and a traceback would be worse.
- Adds `ValueError` for a transaction currency missing from a custom `rates`. The story leaves this case open.
- Amounts in exponent form (`1e3`) or with a leading dot are rejected as "not a number". The story only says "decimal number"; this keeps the text's value exact and the behaviour predictable.

Left out, as the story says: other file formats, live rates, configuration, charts, third-party dependencies, a console script, and any edit to an existing file.

## Verification

From `play1-79db628f23`: run `pip install -e ".[test]"`, then `pytest` (whole suite green). Then by hand: `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` (13 lines, matching Scenario 19), the same with `--base USD --top 1 --json`, and `bad_amount.csv` (exit 3 and the exact stderr).
