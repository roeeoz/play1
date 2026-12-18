# PLAY-207 — implementation log

## What was done
- Added `qa/qa_20261218_s2_reverse.py` with `reverse_words(text)`. It returns `" ".join(reversed(text.split()))`, exactly as in the plan. Words are split on whitespace, runs of whitespace collapse to a single space, and `""` returns `""`.
- Added `qa/test_qa_20261218_s2_reverse.py` with pytest tests for the acceptance case (`"a b c"` → `"c b a"`), a single word and an empty string.
- No other file was changed. Commit: `PLAY-207: add reverse_words() in qa/ with unit test`.

## Departures from the plan
None.

## Verification (run in the turn's virtualenv after `pip install -e ".[test]"`)
- `pytest qa/test_qa_20261218_s2_reverse.py`: 3 passed.
- `pytest` (existing suite, `testpaths = ["tests"]`): 174 passed.
- `python -m doctest qa/qa_20261218_s2_reverse.py`: the docstring example passes.
- `git diff --name-only main...HEAD -- . ':!stories/PLAY-207'` lists only the two new files.
- The repo declares no linter or formatter, so none was run.

## Known limitation (accepted in the plan)
`pyproject.toml` has `testpaths = ["tests"]` and CI runs a bare `pytest`, so CI does **not** collect the new test. It runs only when invoked explicitly: `pytest qa/test_qa_20261218_s2_reverse.py`. Adding `qa` to `testpaths` would break the "change no other file" acceptance criterion.

## Check round 1: findings left open for the merger
- **PLAY-G1 (repo-gate, blocker) and F-2804b77f (review, note): Python source and test are outside `src/`/`tests/`.** These are confirmed. `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md` rule 1 says that Python source lives under `src/` and tests under `tests/`. The story, though, names both paths: `qa/qa_20261218_s2_reverse.py` and `qa/test_qa_20261218_s2_reverse.py`. Its acceptance criterion is also "Change no other file", and the approved plan follows that.
  - **What I did:** I **did not move the files**. Moving them would go against what the story asks and what was approved, and changing the gate is out of scope.
  - **What the merger needs to decide:** either waive PLAY-G1 for this story, or send it back with a changed scope. For example, the helper could go in `src/testbed_utils/`, the test in `tests/`, and `qa/` would be dropped.
  - **Same root cause:** because of `testpaths = ["tests"]`, CI does not collect the new test, as noted above.
- No code changed in this round.
