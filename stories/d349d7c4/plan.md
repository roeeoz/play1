# Plan — QA-20261223B-S3: B motto text file

## Context
The story asks for a small motto text file and a pytest test that checks its contents. Only one repository is involved: `play1`, on branch `halo/feat/d349d7c4-20261223-195101`, with target branch `main`.

The story asks for one line. In the planning chat, the developer chose to add a second line, `Rest, then repeat`, so the file has two lines (see *Departures from the story*).

The published story has no *Linked artifacts* and names no blocker, so it has no unfinished dependencies. The plan therefore has no *Unfinished dependencies* section, and the log's Summary does not open with *Started ahead of its dependencies*.

## The change (play1)
Create these two files and change no other code or content file:

1. **`qa/20261223b-s3/motto.txt`** (new directory and file). UTF-8 text, two lines, each ending with an LF newline:
   ```
   Small steps, every day
   Rest, then repeat
   ```
   Write it with a tool that keeps the bytes exact, for example `printf 'Small steps, every day\nRest, then repeat\n' > qa/20261223b-s3/motto.txt`.
2. **`tests/test_qa_20261223b_s3_motto.py`** (new). Find the file relative to the repo root, the same way `tests/test_qa_20261223_s3_greeting.py` does: `pathlib.Path(__file__).resolve().parent.parent / "qa" / "20261223b-s3" / "motto.txt"`. Read it with `read_text(encoding="utf-8")`, then check:
   - `content.splitlines() == ["Small steps, every day", "Rest, then repeat"]`, meaning exactly these two lines, in this order;
   - `content.endswith("\n")`, meaning the file ends with a newline.

## Decisions
- The second line's text and its place (after the original line) come from the developer's answer in the planning chat.
- The test reads text, not raw bytes, so a checkout that rewrites line endings (for example with `core.autocrlf`) does not fail it.
- No `conftest.py`, fixtures or package import are needed. The test uses only the standard library.
- Checked in the repo:
  - `pyproject.toml` has `[tool.pytest.ini_options] testpaths = ["tests"]` and a `test = ["pytest>=8"]` extra, so pytest collects the new test from `tests/`.
  - `.factory/testing.md` names `pip install -q -e ".[test]" && pytest` as the local gate.
  - `.gitignore` ignores `*.egg-info/`, `.pytest_cache/` and `__pycache__/`, so installing and running the tests leave no untracked files.

## Tests / verification
- From the repo root, run `pip install -q -e ".[test]" && pytest`. The whole suite must pass, including the new test.
- Run `git status` and `git diff --stat main...HEAD`. Apart from the plan folder below, they must show only the two new files.
- If the install or the test run leaves any other untracked file, do not commit it and do not edit `.gitignore` to hide it. Stage only the two new files by name, and record the stray file in the implementation log.

## Departures from the story
- **Two lines instead of one:** the story says the file "holds one line" and that the test checks "exactly that one line". At the developer's request, the file also has the second line `Rest, then repeat`, and the test checks exactly both lines.
- **"Change no other file":** the platform also commits this story's plan folder, `stories/d349d7c4/` (`plan.md`, `implementation-log.md`), to the same branch of `play1`, as it does for every story: this plan is already committed there as `stories/d349d7c4/plan.md`. The build does not create or stage these files itself. So the merge request shows those two files as well. They are the story's records, not changes to the code.

## Left out
- No changes to the README, the CI, `.gitignore` or other QA files.
