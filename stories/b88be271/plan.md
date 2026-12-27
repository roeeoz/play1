# Plan: `testbed-wordcount` command line tool

## Context
The story asks for a new console script, `testbed-wordcount`, in the `testbed-utils` package (repo `roeeoz/play1`, target branch `bench/lean-prompts`). It takes one file path and prints the number of words in the file. A missing file prints a short error to stderr and exits with code 2.

## The change (repo `play1-79db628f23`)

1. **New `src/testbed_utils/wordcount.py`**, written like the existing `hello.py` and `numsummary.py`: a module docstring, a `_DESCRIPTION` constant of 76 characters or fewer, and a `main()` that builds `argparse.ArgumentParser(prog="testbed-wordcount", description=_DESCRIPTION)`.
   - It takes one required positional argument, `path`.
   - It reads the file with `Path(path).read_text(encoding="utf-8", errors="replace")`.
   - It counts words with the existing `word_count` in `src/testbed_utils/textutils.py` (line 46), which returns `len(text.split())`. The plan does not add a second counting function.
   - It prints the count alone on one line, for example `4`, and exits 0.
2. **`pyproject.toml`**: add `testbed-wordcount = "testbed_utils.wordcount:main"` under `[project.scripts]`, next to the other tools.
3. **New `tests/test_wordcount.py`**: see Tests below.

## Decisions
- **What counts as a word:** a whitespace-separated token, the definition the package already has in `textutils.word_count`.
- **Output:** the count alone, for example `4\n`, with no file name and no label, so scripts can use it directly.
- **Encoding:** the file is read as UTF-8, the encoding `numsummary.read_text` already uses. `errors="replace"` stops a file that is not valid UTF-8 from failing. Invalid bytes become U+FFFD, which is not whitespace, so the word count is still correct for any ASCII-compatible encoding.
- **Errors:** if the file is missing (`FileNotFoundError`), the tool prints one line to stderr, `Error: cannot read '<path>': <reason>`, writes nothing to stdout, and exits 2. A wrong number of arguments is rejected by argparse, which also exits 2.
- **An empty file** prints `0` and exits 0.
- **No limit on where the path points:** `numsummary.py` refuses paths outside the current directory. The story does not ask for that limit, and the tool only reads a file the user names, so the plan leaves it out.

## Departures from the story
- **Other read failures** are treated like a missing file. This covers a directory, a file the user may not read, and any other `OSError`, and each gets the same one-line error and exit 2. The story names only the missing file. The plan extends it because otherwise these cases would end in a Python traceback with exit 1. If this is unwanted, narrowing the `except` clause to `FileNotFoundError` undoes it.

## Tests (`tests/test_wordcount.py`)
The tests use a `run_main(args)` helper like the one in `tests/test_num_summary_cli.py`: it patches `sys.argv`, redirects stdout and stderr, and catches `SystemExit`. Each test creates its files under `tmp_path`.
- **Normal file:** words spread over several lines, separated by a mix of spaces, tabs and newlines, give the right count, exit 0 and an empty stderr.
- **Empty file:** prints `0` and exits 0.
- **Not valid UTF-8:** a file such as `b"caf\xe9 au lait\n"` counts as 3 and exits 0.
- **Missing file:** exits 2, leaves stdout empty, and writes exactly one line to stderr that starts with `Error:`.
- **Directory path:** exits 2 with the same one-line error. This covers the extension above.
- **No argument:** exits 2, because argparse rejects it.
- **`--help`:** exits 0 and shows `_DESCRIPTION`.

**Running the tests:**
- **The build runs:** `pytest tests/test_wordcount.py`, and a review of the whole diff (step 1 of the `finish-change` skill).
- **The rules conflict on the full suite.** The repository's `CLAUDE.md` asks every change to run the full `pytest` through `finish-change`. The repository's `.factory/testing.md` says the opposite for build sessions: the whole suite is not run in the session (it takes about two minutes, mostly `test_end_to_end_slow.py`), and it runs after the session at the factory's test gate and in CI.
- **This plan follows `.factory/`,** because the platform's rules put `.factory/` ahead of `CLAUDE.md` where they differ. The full suite still runs before merge.

## Left out
- Reading from stdin, accepting multiple files, and counting lines or characters. The story asks for one file path and a word count only.
- README changes, because the README does not list the command line tools.
