# Plan — Q7BS3-3: add `qa/qa-20261207b-aw3.md`

## Context
This QA story asks for one marker file, `qa/qa-20261207b-aw3.md`, "containing the single line `QA-20261207B-AW3 ok`, nothing else."

The story is tracked as `Q7BS3-3`. The platform assigned that key and uses it in the work branch name (`halo/feat/q7bs3-3-20261208-092432`) and the plan folder (`stories/Q7BS3-3/`). `QA-20261207B-AW3` in the title is the marker text, not a tracker key.

## Change
- Create `qa/qa-20261207b-aw3.md` in the `roeeoz/play1` checkout on the work branch. Its content is exactly `QA-20261207B-AW3 ok\n`: 20 bytes, LF line ending, no BOM, no heading and no other lines. To write it: `printf 'QA-20261207B-AW3 ok\n' > qa/qa-20261207b-aw3.md`.
- Commit it as a single commit: `Q7BS3-3: add qa/qa-20261207b-aw3.md`. The commit contains that file and nothing else. Don't push; the platform pushes the branch and opens the merge request.
- Nothing is added or changed anywhere else in the repository: no tests, docs, CI or `stories/` edits. The platform writes `stories/Q7BS3-3/plan.md` and the implementation log in commits of its own, as it did for earlier stories (e.g. PLAY2-134: `docs(...)` commits next to the single delivery commit `11afcf9`). Those commits are not part of this change.

## Decisions / assumptions
- **One line, ending with a newline.** The repo already has a file from the same story series, `qa/qa-20261207b-s1.md` (Q7BS1-1, merged in `0556446`). Its bytes, checked with `od -c`, are `QA-20261207B-S1 ok\n`: one line plus a trailing LF. The new file follows that format. The trailing LF ends the line; it is not an extra line.
- **No other files need to change.** I checked the repo for anything that reads `qa/`. The three `tests/test_qa_*.py` files each test a specific script by name. `.github/` and `pyproject.toml` don't refer to `qa/`. Nothing globs or indexes `qa/*.md`, so no test, doc or CI change is needed.

## Verification
- `od -c qa/qa-20261207b-aw3.md` prints exactly `Q A - 2 0 2 6 1 2 0 7 B - A W 3   o k \n`. `wc -c` reports 20 and `wc -l` reports 1.
- `git show --stat HEAD` (the delivery commit) lists only `qa/qa-20261207b-aw3.md`.
- Test gate: under `.factory/testing.md` the `pytest` layer is `runBy: canonical-gate`. CI (`.github/workflows/ci.yml`) runs it on the merge request at the exact head, so that run counts. A local run is optional and only a convenience: `pip install -e ".[test]"` needs network access to the package index. If the install can't reach the index, the build skips the local run, says so in the implementation log, and relies on the CI run. The change adds one non-code file that no test reads, so it cannot affect the result.
