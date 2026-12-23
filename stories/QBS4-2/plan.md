# Plan — QBS4-2: QA-20261223B-S4 X alpha note

## Context

The story asks for one new text file, `qa/20261223b-s4/alpha.txt`, holding the line `alpha one`, and a pytest test that checks it. This story blocks QBS4-3. It has no blockers of its own, so the plan has no *Unfinished dependencies* section.

Repo conventions checked in `play1`:
- `.factory/testing.md`: the gate is `pip install -e ".[test]" && pytest` from the repo root. `pyproject.toml` sets `testpaths = ["tests"]`. There is no conftest.py.
- Similar QA note files, e.g. `qa/20261223-s3/note.txt`, are one line of text ending in a single `\n` (LF).
- QA tests, e.g. `tests/test_qa_s3_greeting.py` and `tests/test_qa_20261223_s3_greeting.py`, find files from `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`.

## The change (repo `play1`, branch `halo/feat/qbs4-2-20261223-195119`)

1. **Create `qa/20261223b-s4/alpha.txt`** (this also creates the new directory). Its content is exactly `alpha one\n`: one line with one trailing LF, no CR and no BOM.
2. **Create `tests/test_qa_20261223b_s4_alpha.py`**:
   - `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`
   - `ALPHA = REPO_ROOT / "qa" / "20261223b-s4" / "alpha.txt"`
   - `test_alpha_file_exists`: `ALPHA.is_file()`.
   - `test_alpha_text`: `ALPHA.read_text(encoding="utf-8").rstrip("\n") == "alpha one"`. This checks exactly what the acceptance criterion says ("its text is `alpha one`"). Text mode reads CRLF as `\n`, so the test also passes on a checkout that converts line endings (`core.autocrlf`). The test accepts the file with or without its trailing newline.

Nothing else changes: no README, CI, pyproject or source edits.

## Decisions

- **Trailing newline:** the story says "exactly the line `alpha one`". A line ends with a newline, so the file is written as `alpha one\n`. That matches the sibling files: `od -c qa/20261223-s3/note.txt` shows one line ending in a single `\n`. The test does not depend on that newline. It strips it and compares the text, so it checks exactly what the story asks for and nothing stricter.
- **Test only reads the file:** it does not touch `testbed_utils`, because the story asks for nothing more.

## Tests / verification

- `pip install -q -e ".[test]" && pytest tests/test_qa_20261223b_s4_alpha.py`, then the full `pytest` gate.
- `git diff --stat qa-20261223b-s4-base...HEAD` should list only the two new files in the repository's code.

## Left out

- QBS4-3, the story this one blocks, is out of scope.
- The `slow-tests` CI job added on the base branch is not changed.

## Plan folder

- The story's branch also carries `stories/QBS4-2/`, which holds `plan.md` and the build's `implementation-log.md`.
- That folder comes from the platform's own process, not from this story: the platform writes `plan.md` there, and the build keeps its log there.
- Earlier stories in this repo carry the same kind of folder, e.g. `stories/Q23S5-1/` and `stories/QA30S4-2/`.
- The build does not add anything else there.
- It is not counted as a change against "Nothing else changes", which applies to the repository's code and content.

## Departures from the story

None.
