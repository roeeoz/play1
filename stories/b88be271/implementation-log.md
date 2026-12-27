## Summary

- Adds the `testbed-wordcount` command line tool (`src/testbed_utils/wordcount.py`), registered in `pyproject.toml` under `[project.scripts]`.
- It takes one file path and prints the number of whitespace-separated words in it, counted with the existing `textutils.word_count`. The file is read as UTF-8, and bytes that are not valid UTF-8 are replaced, so they do not cause an error.
- A missing file prints `Error: cannot read '<path>': <reason>` to stderr and exits 2. Beyond what the story asks, as the plan decided, the same applies to any other read failure, such as a directory or a file without read permission.
- Tests are in `tests/test_wordcount.py`.

## Build

- Followed the plan with no departures.
- The error message uses the OS reason (`exc.strerror`, for example "No such file or directory") instead of the full exception text, so the path is not repeated.

## Verification

- `pytest tests/test_wordcount.py tests/test_textutils.py`: 22 passed.
- Ran the installed `testbed-wordcount` on a real file (it printed `4`, exit 0), on a missing path (one error line on stderr, exit 2), and with `--help`.
- As `.factory/testing.md` says, the full `pytest` suite and the `finish-change` review were not run in this session. They run at the later review and test steps.
- No screenshots: this is a command line tool with no UI.
