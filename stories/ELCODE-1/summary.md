# ELCODE-1: Monthly expense report from a CSV ledger

## 1. Your choice

None.

## 2. Decided differently from what was asked

None. The plan does what the story asks. Where the story is silent, section 4 records what the plan decided.

## 3. What changes for people

- Developers get a new command, `python -m ledger report FILE --month YYYY-MM [--base ILS|USD|EUR] [--top N] [--json]`. It prints one month's transaction count, income, expense, net and category totals, either as plain text or as JSON. In the JSON, amounts are strings, so no precision is lost.
- Exit codes:
  - 0: the report was printed.
  - 2: the command line is wrong, or the file can't be opened.
  - 3: the file has a bad row. stderr shows `error: FILE:LINE: reason`, and nothing goes to stdout.
- Python code can use the same pieces directly through the `ledger` package: the CSV parser, the transaction record, the report and the fixed rates.
- No existing command, file or behaviour in the repository changes. No new console command is installed. The entry point is `python -m ledger`.

## 4. Decisions and assumptions

**Decisions**
- **One new package with three parts:** parsing, the report and the command line, plus three test files and four sample ledgers. Only the Python standard library is used. Not chosen: a third-party CSV or money library, which the story rules out.
- **Strict amount format:** an amount must be a plain decimal, such as `-12.50` or `+3`. `1e3`, `.5` and `1_000` are rejected as "not a number", although Python's `Decimal` would accept them. Reason: a ledger value should read the same to a person and to the parser. Not chosen: accepting whatever `Decimal` accepts.
- **Dates are checked against the `YYYY-MM-DD` pattern first, then as a real calendar date.** Python's own ISO date parser is not used, because on newer Python versions it also accepts other forms.
- **One error per row:** when a row has several problems, the first one found is reported. The order is field count, empty id, duplicate id, date, amount, currency, category. The story fixes the messages but not this order.
- **Line numbers:** an error names the physical line the row starts on. Blank lines count. A memo in quotes that spans several lines is reported on its first line.
- **Header:** the header is the first line that isn't blank. If blank lines come before it, header errors name the header's real line rather than line 1. In every case the story describes, the header is on line 1, so the result is the same.
- **Text with a BOM:** a byte-order mark is ignored whether the ledger comes from a file or as text in memory. This keeps the two ways of reading identical, as the story requires.
- **Category order:** categories are sorted by their rounded (displayed) total, largest first, and ties are broken by name. Not chosen: sorting by the unrounded total, which could order two categories differently from what the reader sees.
- **No negative zero:** a figure that rounds to zero is shown as `0.00`, never `-0.00`.
- **Own rounding settings:** the report does its arithmetic with fixed precision and half-to-even rounding of its own, so global `Decimal` settings changed elsewhere in a program cannot change the figures.
- **Non-UTF-8 file:** exits 3 with `error: FILE: not UTF-8 text`. The story doesn't cover this case. It is treated as a data problem, the same as a bad row. Not chosen: exit 2, which the story uses for usage errors.
- **Command-line tests** run the real `python -m ledger` in a subprocess, from the repository root, as the story requires.

**Assumptions**
- *Checked in the repo:* the build settings discover any package under `src/`, so the new package installs without editing `pyproject.toml`.
- *Checked in the repo:* CI runs `pip install -e ".[test]"` and then `pytest` on Python 3.12. No linter or formatter is configured.
- *Checked by calculation:* the planned sample ledger gives the story's exact figures:
  - March in ILS: 12925.00 / -3025.50 / 9899.50.
  - March in USD: 3493.24 / -817.70 / 2675.54, with salary 3243.24 and freelance 250.00.
  - Rounding: 0.05 ILS in EUR gives 0.01, and three of them give 0.04.
- *Checked in the repo:* earlier stories, such as PLAY2-1, merged their `stories/<story>/` folder along with the code. This story's plan, summary and build log will merge the same way. If those should stay off `main`, the person merging has to leave that folder out.
- *Not checked:* that an editable install made before the package existed finds it without reinstalling. The build reinstalls before testing. CI always installs fresh, so CI is unaffected either way.

## 5. Removed or switched off

Nothing.

## 6. Data, security and privacy

- The command reads only the file named on its command line and keeps nothing: no cache, no configuration and no files written.
- It makes no network calls. The exchange rates are fixed in the code and never fetched.
- Errors name the file path and line number, and the reason quotes the bad value, for example `amount '-2.505'`. If a ledger holds sensitive memos, a memo never appears in an error. Ids, dates, amounts and currencies can.
- The test ledgers are made-up data, with no personal or identifying information.
- No new dependencies are added.

## 7. Between repositories

None. This is one repo, `roeeoz/play1`, with no shared contract. It has no blockers and nothing has to land first.

## 8. Risks, and what was not tried

- The figures do not have to add up: income + expense can differ from net by 0.01, because each figure is rounded on its own. The story asks for this explicitly, but a reader may take it for a bug.
- The fixed rates (USD 3.70, EUR 4.00) will drift from real rates. The story asks for them; Python callers can pass their own rates, but the command line can't.
- Tested only on the Python version CI uses (3.12) and the local one. Python 3.10, the repo's stated minimum, was not run.
- Very large ledgers were not tried. The whole file is parsed into memory.

## 9. Done when

| Check | Expected |
|---|---|
| `python -m ledger report tests/fixtures/ledger/sample.csv --month 2026-03` | exit 0, empty stderr, the 13 lines of scenario 19 |
| the same with `--base USD --top 1 --json` | the JSON object of scenario 20 |
| the same with `--month 2026-05` | exit 0, ends with `income: 0.00`, `expense: 0.00`, `net: 0.00`, `categories: none` |
| no subcommand, missing `--month`, `--month 2026-13`, `--top 0`, `--base GBP`, missing file | exit 2, empty stdout, a message on stderr |
| `bad_amount.csv` | exit 3, empty stdout, stderr exactly `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places` |
| `python -m ledger report --help` | exit 0, stdout mentions `--month` |
| each bad-row case of scenarios 5–7 | the exact line and reason given in the story |
| `pytest` after `pip install -e ".[test]"` | the whole suite passes, existing tests included |
| files the merge request changes | only new files under `src/ledger/`, `tests/test_ledger_*.py`, `tests/fixtures/ledger/` and `stories/ELCODE-1/`; no existing file modified or deleted |
| imports in `src/ledger/` | standard library only |
