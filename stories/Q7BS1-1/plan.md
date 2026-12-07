# Q7BS1-1 — QA-20261207B-S1: add qa/qa-20261207b-s1.md

## Context
The story asks for a one-line marker file `qa/qa-20261207b-s1.md` in `roeeoz/play1` (target branch `main`), whose only line is exactly `QA-20261207B-S1 ok`, with no other file changed. The file does not exist on the work branch `halo/feat/q7bs1-1-20261207-192838` (cut from `main` at `3cb85f9`). The `qa/` directory already exists and holds earlier QA marker files (e.g. `qa/qa-20261207-s3.md`), so no new directory or convention is needed.

The story text is self-contained, and the plan follows it as published. The Jira ticket `Q7BS1-1` could not be read (404), so its comments and attachments, if any, were not checked. The build makes no tracker lookup.

## Change
Create `qa/qa-20261207b-s1.md` with exactly one line, LF-terminated (single trailing newline, matching the existing `qa/*.md` files):

```
QA-20261207B-S1 ok
```

No heading, no blank lines, no trailing whitespace, no CRLF. Commit only this file on `halo/feat/q7bs1-1-20261207-192838`, message starting `Q7BS1-1:` (e.g. `Q7BS1-1: add qa/qa-20261207b-s1.md`), matching earlier factory commits such as `11afcf9 PLAY2-134: add qa/qa-20261207-s3.md`. The build does not push or open the MR; the platform does.

## Departure from the story: "No other file changes"
The build's own commit changes exactly one file, `qa/qa-20261207b-s1.md`, and nothing else. The platform, not the build, also commits the story's plan folder (`stories/Q7BS1-1/plan.md`, `implementation-log.md` and similar) to the same work branch. Every earlier factory story did the same: commit `3cb85f9` on `main` merged `stories/PLAY2-134/` together with `qa/qa-20261207-s3.md`. The build cannot keep those files out. So the merge request's diff against `main` will hold `stories/Q7BS1-1/` alongside the marker file, and read literally, this does not meet the criterion "No other file changes". The plan does not redefine the criterion. Whoever merges decides whether to accept the plan folder or remove it before merging; the marker file does not depend on it either way.

## Verification
- `cat -A qa/qa-20261207b-s1.md` prints exactly `QA-20261207B-S1 ok$` (no `^M`).
- `wc -l qa/qa-20261207b-s1.md` gives `1`; `wc -c` gives `19`.
- `git show --stat --format= HEAD` for the build's commit lists only `qa/qa-20261207b-s1.md`.
- `git diff --name-only main...HEAD -- . ':!stories/Q7BS1-1'` prints only `qa/qa-20261207b-s1.md`. Any other path is a failure. The excluded folder is the platform's (see above), not an allowance for the build.
- Repo gate, which `.factory/testing.md` declares as the repo's required check: `pip install -q -e ".[test]" && pytest` still passes. Afterwards, `git status --porcelain` must be empty, so no install or test artifact is left in the tree. No `CI_FAIL` file is added at the repo root.
