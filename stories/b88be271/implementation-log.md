## Summary

- Adds the `testbed-wordcount` command line tool (`src/testbed_utils/wordcount.py`), registered in `pyproject.toml` under `[project.scripts]`.
- It takes one file path and prints the number of whitespace-separated words in it, counted line by line with the existing `textutils.word_count`, so memory stays flat on large files. The file is read as UTF-8: a leading byte-order mark is dropped (`utf-8-sig`), and bytes that are not valid UTF-8 are replaced, so they do not cause an error.
- A missing file prints `Error: cannot read '<path>': <reason>` to stderr and exits 2. Beyond what the story asks, as the plan decided, the same applies to any other read failure, such as a directory or a file without read permission.
- Tests are in `tests/test_wordcount.py`.

## Build

- Departures from the plan:
  - The plan had the build run a review of the whole diff (step 1 of `finish-change`). The first build turn did not run it. The platform's separate review then covered the whole diff, and its findings are fixed below.
  - The file is read as `utf-8-sig` instead of `utf-8`. Otherwise a leading BOM (U+FEFF, which is not whitespace) counted as a word, so a BOM-only "empty" file printed `1`.
  - The file is counted line by line instead of with one `read_text`. This gives the same total, because newlines are whitespace, and memory no longer grows with file size. A single very long line is still held in memory whole.
- The error message uses the OS reason (`exc.strerror`, for example "No such file or directory") instead of the full exception text, so the path is not repeated.

## Verification

- `pytest tests/test_wordcount.py tests/test_textutils.py`: 25 passed. `tests/test_wordcount.py` also passes with `COLUMNS` set to 20, 35, 40 and 60, and under `pytest -s`.
- Fixes after the platform's checks (round 1):
  - Added tests for a BOM-only file (prints `0`), a BOM before text, and a file with many lines.
  - The `--help` test now normalizes whitespace before matching `_DESCRIPTION`, like `tests/test_hello_cli.py`, so argparse wrapping on a narrow terminal does not break it.
  - The log entry that said the build followed the plan with no departures is corrected above.
- Fix after the platform's checks (round 2):
  - The round 1 `--help` fix was incomplete. At some widths (for example `COLUMNS=35` or `40`), argparse breaks "whitespace-separated" at its hyphen, which whitespace normalization cannot undo.
  - The test now pins `COLUMNS=200` with `monkeypatch`, so it no longer depends on the terminal width.
- Ran the installed `testbed-wordcount` on a real file (it printed `4`, exit 0), on a missing path (one error line on stderr, exit 2), and with `--help`.
- As `.factory/testing.md` says, the full `pytest` suite was not run in this session. It runs at the factory's test gate and in CI.
- No screenshots: this is a command line tool with no UI.
