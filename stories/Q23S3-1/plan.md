# Plan — Q23S3-1: QA-20261223-S3 note file

## Context
The story asks for one new text file in the `play1` repo, `qa/20261223-s3/note.txt`, with one line: `note from QA-20261223-S3`. It asks for no test and no other change. This story blocks Q23S3-2. Nothing blocks this story, so the plan has no *Unfinished dependencies* section.

## The change: `play1` (target branch `main`)
- **Create** `qa/20261223-s3/note.txt`, containing exactly `note from QA-20261223-S3` plus one trailing LF.
  - The target is checked: on the work branch at `ede6b4d` there is no `qa/20261223-s3/` directory, and nothing on `origin/main` matches `20261223`. This is a create, not an overwrite. The build checks again before writing, and stops if the file has appeared since.
- No code, test, CI or docs change.

## Decisions
- **Trailing period (this is a reading of the story's wording, not something the story states):** the story's sentence "with the single line: note from QA-20261223-S3." ends with a period. The plan reads that period as ending the sentence, so the file's line has no period.
  - If the period was meant to be part of the line, it is a one-character fix in the MR.
- **Trailing newline:** the file ends with a single LF, with no CRLF, no BOM and no blank line after the text. This follows the POSIX text-file convention. It also matches the repo: all 13 existing files under `qa/` (`*.sh`, `*.md`, `20261109-s1/a.sh`, `20261110-s3/*`) end in one LF.
- **Plan-folder files:** `stories/Q23S3-1/plan.md` and the build's `stories/Q23S3-1/implementation-log.md` are the platform's record of the story, and the platform keeps them on the work branch. Earlier stories show this: for example `stories/PLAY-207/` holds `plan.md` and `implementation-log.md` on `main`.
  - The platform does not count them as a change to the repo.
  - The story's "one new file … no other change" applies to everything outside `stories/Q23S3-1/`. Outside that folder, the diff is exactly `qa/20261223-s3/note.txt`.
- **Commit message:** `Q23S3-1: QA-20261223-S3 add qa/20261223-s3/note.txt`.

## Tests
- No test is added, because the story says "No test".
- Effect on the gate: pytest runs only `tests/` (`testpaths = ["tests"]` in `pyproject.toml`). No test there walks `qa/`:
  - The tests that touch `qa/` open fixed, named scripts.
  - The only directory listings are `tests/test_hello_sh.py` (the folder of `hello.sh`) and `tests/test_play1_cli.py` (`src/`).
  - The new file cannot change any test result.
- Verification in the build:
  1. `cat -A qa/20261223-s3/note.txt` prints exactly `note from QA-20261223-S3$`.
  2. `git diff --stat main...HEAD -- . ':!stories/Q23S3-1'` lists only `qa/20261223-s3/note.txt`.
  3. Run the repo's gate once: `pip install -q -e ".[test]" && pytest`, from `.factory/testing.md`. Expect the same result as on `main`. CI's `test` job on the MR is the authoritative check.

## Left out
- No test, README or index entry for the note, as the story says.
- No work for Q23S3-2. That story does its own work.

## Departures from the story
None in scope. The one interpretive call is the trailing period, under *Decisions*.
