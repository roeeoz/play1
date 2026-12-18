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

## Follow-up: docstring sentence (requested in the story chat)
- **What was asked:** in the Halo story chat, a person asked for one sentence in the `reverse_words` docstring saying that runs of whitespace collapse to a single space, and nothing else changed.
- **What I did:** I added "Runs of whitespace in *text* collapse to a single space in the result." to `qa/qa_20261218_s2_reverse.py`. No other line changed.
- **Commit:** `PLAY-207: document whitespace collapsing in reverse_words docstring`.
- **Checks:**
  - `pytest qa/test_qa_20261218_s2_reverse.py`: 3 passed.
  - `python -m doctest qa/qa_20261218_s2_reverse.py`: passes.
  - A manual check of `reverse_words('a   b\t c')` returns `'c b a'`, which matches the new sentence.
- **Still open:** PLAY-G1 (layout gate), as described above.

## Check round 2: same conflict, still left for the merger
- **PLAY-G1 and PLAY-G1-test (repo-gate, blockers) and F-2804b77f (review, note):** these are the same layout-rule conflict described under check round 1.
  - The gate now reports the module and the test as separate findings.
  - **What I did:** I **left the files in `qa/`**. The story names those exact paths and says to change no other file.
  - **Why:** moving the files under `src/`/`tests/` changes the approved scope. Exempting `qa/` changes the gate. Both are a person's decision, not this build's, and both findings are marked not resolvable by the build.
- **What the merger needs to do:** waive PLAY-G1 for this story, or send the story back with a new scope.
- No code changed in this round.
