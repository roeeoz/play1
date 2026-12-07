# PLAY2-129 — implementation log

## What was done
- Added `qa/qa-20261205-s3.md` with exactly one line, `QA sanity run QA-20261205-S3 was here.`, ending in a single LF. It has no BOM, heading or blank lines.
- Commit `8a561fd` ("PLAY2-129: add QA marker qa/qa-20261205-s3.md") changes only that file.

## What I ran
- `cat -A qa/qa-20261205-s3.md` printed `QA sanity run QA-20261205-S3 was here.$`. `wc -l` printed `1` and `wc -c` printed `39`.
- `git check-ignore qa/qa-20261205-s3.md` matched nothing, so the file is tracked.
- In the turn's virtualenv (Python 3.12.15): `pip install -q -e ".[test]" && pytest` ran 171 tests and all passed. I then removed the ignored leftovers (`.pytest_cache/`, `src/testbed_utils.egg-info/`), and `git status --porcelain --ignored` showed nothing.
- `git diff --name-only main...HEAD` printed `qa/qa-20261205-s3.md`, `stories/PLAY2-129/plan.md` and `stories/PLAY2-129/approval.json`.

## Departures and notes
- The plan expected the diff against `main` to hold only the marker file plus `plan.md` and `implementation-log.md`. The branch also has `stories/PLAY2-129/approval.json`. The platform committed it to the plan folder before this build, and the build did not touch it. Like the plan folder itself (see the plan's "Departure from the story"), it is outside the story's own change. The story's own change touches only `qa/qa-20261205-s3.md`.
- Nothing else departs from the plan.

## Not verified here
- CI (`.github/workflows/ci.yml`) has not run on this head. Its result on the merge request is the record.
