# Implementation log — ELCODE-1: monthly expense report from a CSV ledger

## What was built

This adds a new package, `ledger`, which uses only the standard library and is discovered from `src/` by the existing manifest. The diff only adds files. No existing file changes, and `pyproject.toml` gets no new console script.

| File | Contents |
|---|---|
| `src/ledger/model.py` | `Transaction` (frozen dataclass), `LedgerError(line, reason)`, `CURRENCIES` |
| `src/ledger/parser.py` | `parse_lines(lines)`, `parse_csv(path)` (`utf-8-sig`, `newline=""`, delegates to `parse_lines`) |
| `src/ledger/report.py` | `RATES` (read-only mapping), `CategoryTotal`, `MonthlyReport` (with `to_dict()`), `validate_month`, `monthly_report` |
| `src/ledger/cli.py`, `__main__.py` | `python -m ledger report FILE --month YYYY-MM [--base ILS\|USD\|EUR] [--top N] [--json]` |
| `tests/fixtures/ledger/` | `sample.csv`, `bom_blank.csv` (starts with `EF BB BF`, checked with `xxd`), `empty.csv` (0 bytes), `bad_amount.csv` |
| `tests/test_ledger_parser.py` | AC 1–8 |
| `tests/test_ledger_report.py` | AC 9–18 |
| `tests/test_ledger_cli.py` | AC 19–25 (through `subprocess` with `[sys.executable, "-m", "ledger", …]`, no `sys.path` changes) |

There are three commits, one per work item (t1, t2, t3), then one fix commit from review round 1 and one test commit from review round 2 (below). Each commit can be imported on its own: t1's `__init__.py` exports only the model and the parser, and t2 adds the report exports.

## Departures from the plan

None in behaviour. The build follows the plan's locked decisions and its readings where the story is silent:
- a rounded zero is shown as `0.00`, never `-0.00`
- categories are ordered by their rounded absolute total, then by name
- an amount must have the form `-?digits[.digits]`
- rows are checked in this order: field count, id, date, amount, currency, category, duplicate id
- a FILE that is not UTF-8, or is a directory, exits 2 with `cannot read …`
- malformed CSV quoting is a bad row: `malformed CSV: <csv message>` at the row's start line, exit 3 (added in review round 1). This includes a space after a closing quote (review round 2).

## Review round 1

- **F-2486998a, an unclosed quote swallows later rows: fixed.** `parse_lines` now reads with `csv.reader(..., strict=True)`, and turns a `csv.Error` into `LedgerError(line, "malformed CSV: <csv message>")` at the line where the bad row starts (`_next_row` in `src/ledger/parser.py`). Rows that RFC 4180 counts as valid parse the same as before; this was checked against a space *before* an opening quote and a quote inside an unquoted field. **Correction (round 2):** text after a closing quote, including a plain space (`...,"m" ` or `"c" ,m`), used to be added to the field and then removed by the AC 2 strip. It is now rejected; see F-f5818424 below. The CLI turns this into exit 3, the same as any other bad row.
  - The new reason is a reading of mine, because the story names no reason for malformed CSV.
  - The reviewer's own example now gives `error: …:5: malformed CSV: unexpected end of data` with exit 3. That example is the sample file with t004's memo opened by a quote that is never closed.
  - Tests added in `tests/test_ledger_parser.py`: an unclosed quote followed by a blank line and a valid row (line 2), `"x"y` (line 3), and a malformed header (line 1). `tests/test_ledger_cli.py` adds an exit-3 case through the CLI.
- **F-8153f66c, no test for a FILE that is not UTF-8: fixed.** `test_file_not_utf8_is_usage_error` writes a byte `\xff` file and asserts exit 2, empty stdout and `cannot read <path>` on stderr.
- **F-60dbada2, the t1 commit could not be imported: fixed** by rewriting the branch, which had not been pushed. The t1 commit's `__init__` no longer imports `ledger.report`. The t3 tree is byte-identical to the one before the rewrite (`git diff` was empty), and `import ledger` was checked at the t1 commit in a separate worktree.
- **F-e4520892, README does not mention `ledger`: left as it is.** The story rules out "changes to any existing file of the repository", so documenting `python -m ledger` in `README.md` is a follow-up for the person merging.

## Review round 2

- **F-f5818424, a space after a closing quote now exits 3: kept, and recorded as a reading.** A quoted field followed by a space or any other character (`"m" ` at a line end, `"c" ,m`) raises `LedgerError(line, "malformed CSV: ',' expected after '\"'")` at that row's line, and the CLI exits 3. RFC 4180 counts such a row as malformed. It is the same kind of fault as `"x"y`, and the error is loud and points at the right line instead of giving a wrong total.
  - I read AC 2's trimming as applying to the field text the CSV reader returns. A space *before* an opening quote still makes the field unquoted, so ` "m"` becomes `"m"` (quotes kept), the same as in non-strict mode.
  - The alternative was a hand-written quote-state pre-lexer in front of `csv`, to drop spaces after a closing quote. I judged that more risk than the case is worth. The person merging can ask for it.
  - Tests in `tests/test_ledger_parser.py`: two new cases in `test_malformed_quoting_raises_at_the_rows_line`, plus `test_space_before_opening_quote_is_part_of_an_unquoted_field`.
- **F-e4520892, README: still left as it is**, for the reason given in round 1.

## What was run

The environment was the turn's virtualenv on **Python 3.14.6**, set up with `pip install -e ".[test]"`.
- `pytest` (the whole suite): **227 passed** (173 existing tests plus 54 new ones). After review round 1: **232 passed**. After review round 2: **235 passed**.
- Manual runs of `python -m ledger`:
  - `report tests/fixtures/ledger/sample.csv --month 2026-03` printed the 13 lines of AC 19 and exited 0.
  - `--base USD --top 1 --json` printed the AC 20 object.
  - `--month 2026-05` ended with `categories: none`.
  - `bad_amount.csv` printed `error: tests/fixtures/ledger/bad_amount.csv:3: amount '-2.505' has more than 2 decimal places` and exited 3.
  - The sample file with an unclosed quote on line 5 printed `error: …:5: malformed CSV: unexpected end of data` and exited 3.
  - A missing file, a file that is not UTF-8, a directory, and no subcommand each exited 2 with a message on stderr.
- The repository has no linter or formatter configured (`.factory/testing.md`), so none was run.
- `git diff --stat main...HEAD` outside `stories/` lists only the 13 new files.

## Not verified here

- **Python 3.12 (CI) and 3.10 (the repository's `requires-python` floor):** neither interpreter is on this machine. The code avoids APIs added after 3.10 (no `date.fromisoformat`, and regexes use `[0-9]`). The `csv` error messages the new tests assert have been the same since well before 3.10. The CI run at the head commit is the record for 3.12.
- **RK1 and RK2:** the story cites these risks but never defines them, so no coverage is claimed for them.
