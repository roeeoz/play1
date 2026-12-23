# Plan — QA-20261223B-S3: B motto text file

## Context
The story asks for a one-line text file and a pytest test that checks its contents. Only one repository is involved: `play1`, on branch `halo/feat/d349d7c4-20261223-195101`, with target branch `main`.

The published story has no *Linked artifacts* and names no blocker, so it has no unfinished dependencies. The plan therefore has no *Unfinished dependencies* section, and the log's Summary does not open with *Started ahead of its dependencies*.

## The change (play1)
Create these two files and change no other code or content file:

1. **`qa/20261223b-s3/motto.txt`** (new directory and file). It holds the single line `Small steps, every day` followed by an LF newline, in UTF-8. Write it with a tool that keeps the bytes exact, for example `printf 'Small steps, every day\n' > qa/20261223b-s3/motto.txt`.
2. **`tests/test_qa_20261223b_s3_motto.py`** (new). Find the file relative to the repo root, the same way the existing `tests/test_qa_20261223_s3_greeting.py` does: `pathlib.Path(__file__).resolve().parent.parent / "qa" / "20261223b-s3" / "motto.txt"`. Read it with `read_text(encoding="utf-8")`, then check exactly what the story asks:
   - `content.splitlines() == ["Small steps, every day"]`, meaning exactly that one line;
   - `content.endswith("\n")`, meaning it ends with a newline.

## Decisions
- The test checks only what the story asks. It has no byte-exact or no-`\r` check, so a checkout that rewrites line endings (for example with `core.autocrlf`) does not fail it.
- No `conftest.py`, fixtures or package import are needed. The test uses only the standard library.
- Checked in the repo:
  - `pyproject.toml` has `[tool.pytest.ini_options] testpaths = ["tests"]` and a `test = ["pytest>=8"]` extra, so pytest collects the new test from `tests/`.
  - `.factory/testing.md` names `pip install -q -e ".[test]" && pytest` as the local gate.
  - `.gitignore` ignores `*.egg-info/`, `.pytest_cache/` and `__pycache__/`, so installing and running the tests leave no untracked files.

## Tests / verification
- From the repo root, run `pip install -q -e ".[test]" && pytest`. The whole suite must pass, including the new test.
- Run `git status` and `git diff --stat main...HEAD`. Apart from the plan folder below, they must show only the two new files. The suite must pass with nothing else changed, and no install artifacts may appear.

## Departures from the story
- "Change no other file": the platform also commits this story's plan folder, `stories/d349d7c4/` (`plan.md`, `implementation-log.md`), to the same branch of `play1`, as it does for every story; earlier stories' folders are already tracked under `stories/`. So the merge request shows those two files as well. They are the story's records, not changes to the code.

## Left out
- No changes to the README, the CI, `.gitignore` or other QA files.
