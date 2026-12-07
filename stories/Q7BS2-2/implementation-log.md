# Implementation log — Q7BS2-2: add `qa_s2_double(n)` to testbed_utils

## What was done
I built the plan as approved, with no departures. Commit `feat(Q7BS2-2): add qa_s2_double helper and its pytest test` adds exactly two files:
- `src/testbed_utils/qa_s2.py`: `qa_s2_double(n)` returns `n * 2`. It has a plain docstring, no type hints and no input checks.
- `tests/test_qa_s2.py`: one test, `qa_s2_double(3) == 6`.

`__init__.py`, `web/`, `pyproject.toml`, the README and CI were not changed.

## Verification (run in the turn's virtualenv, after `pip install -e '.[test]'`)
- `python -m pytest tests/test_qa_s2.py`: 1 passed.
- `python -m pytest` (whole suite, `testpaths = ["tests"]`): 172 passed.
- `python -c "from testbed_utils.qa_s2 import qa_s2_double; assert qa_s2_double(3) == 6"`: ok.
- `git diff --stat origin/qa-20261207b-s2-base...HEAD` lists only the two new files plus `stories/Q7BS2-2/` (`plan.md`, `approval.json`, and this log once the platform commits it).

## Note for the person merging: the story folder is in this MR
The acceptance criterion "Nothing outside `src/testbed_utils/qa_s2.py` and `tests/test_qa_s2.py` changes" does **not hold literally** for this MR. The platform puts this story's records in `stories/Q7BS2-2/` (plan, approval, this log) on the same work branch. Earlier stories' folders were merged the same way. If only the two code files should land, drop `stories/Q7BS2-2/` from the MR before merging. The code change itself touches only the two files.

## Not verified here
- The repo's GitHub CI result. The MR's CI run at the head commit is the record for that.

## Second turn (the earlier attempt ended before the platform reported)
The commit was kept, so no code changed. I ran the checks again in a fresh virtualenv and got the same results: `tests/test_qa_s2.py` 1 passed, full suite 172 passed, the import check ok, and the diff against `origin/qa-20261207b-s2-base` is the two code files plus `stories/Q7BS2-2/`.

## Third turn: check finding `TESTS-play1-79db628f23-web-npm-test` (`web: npm test` fails). Left open on purpose, no change made
- **This branch did not cause it.** `git diff --stat origin/qa-20261207b-s2-base...HEAD -- web` is empty, so this branch changes nothing under `web/`.
- **The base fails the same way.** I ran `npm test` in `web/` on this branch and on a worktree of `origin/qa-20261207b-s2-base`. Both gave the same result: `not ok 1 - pre-existing failure` (`error: '1 == 2'`, from `web/broken.test.js:6`), `ok 2 - passes`, pass 1, fail 1.
- **Why the check said the output differs.** The only differences are absolute paths and `duration_ms`. The failing test is the same one. Its own comment (`web/broken.test.js:4`) says it "fails on purpose on the base branch".
- **Why I did not fix it.** The story says "Touch nothing else (in particular, not `web/`)", and the plan lists `web/` as out of scope. Fixing `web/broken.test.js` belongs in a separate story, so the finding stays open for the person merging.
