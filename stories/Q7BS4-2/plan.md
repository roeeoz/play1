# Plan — Q7BS4-2: add qa/qa-20261207b-s4-b.md

## Context
Story Q7BS4-2 (QA-20261207B-S4 B) asks for a new file `qa/qa-20261207b-s4-b.md`
containing exactly one line: `QA-20261207B-S4 B`. It is sequenced after story A
(Q7BS4-1, Done) and blocks story C (Q7BS4-3).

Repo: `roeeoz/play1`, work branch `halo/feat/q7bs4-2-20261207-192855` (cut from
`main` at `3cb85f9`). The `qa/` folder already holds similar one-off QA marker
files (e.g. `qa/qa-20261207-s3.md`), so this follows an existing pattern.

## Open question: story A's work is missing ("after A")
The story says B "comes after story A" and that A (Q7BS4-1) is Done. Checked
on 2026-12-07, read-only:
- `origin/main` = `3cb85f9`, the same commit this branch was cut from, so the
  branch is current with `main`; it does not predate a merged A.
- `qa/qa-20261207b-s4-a.md` is not in `main`'s history (`git log --all`
  finds no commit touching it).
- The remote has no Q7BS4-1 branch (`git ls-remote origin`), and the newest
  pull requests (#253–#256) don't touch A's file. Nothing in the repo shows
  A's change at all.

So the tracker says A is Done, but A's change never reached the repo. There is
nothing to rebase onto. B's change does not read or touch A's file, so the build
can technically go ahead, but the result would be **B on `main` without A**.
That departs from "after A" and is left for the developer to decide when they
approve the plan:
- **Default if approved as is:** build B on the current `main`, and record in
  the implementation log and MR description that A's file was absent.
- **Alternative:** hold B until A's change is merged to `main`, then rebase
  this branch onto it.

Build-time guard: before committing, re-run `git fetch origin main` and check
for `qa/qa-20261207b-s4-a.md`. If A has landed by then, rebase onto
`origin/main` first so that B lands on top of A.

## Change
1. Create `qa/qa-20261207b-s4-b.md` with the single line
   `QA-20261207B-S4 B` followed by a trailing newline (one line, LF, no other
   content).
2. Commit on the work branch, e.g.
   `Q7BS4-2: add qa/qa-20261207b-s4-b.md`. No other files change; push and MR
   are left to the platform.

## Verification
- `cat qa/qa-20261207b-s4-b.md` prints exactly `QA-20261207B-S4 B`;
  `wc -l` reports 1.
- `git diff --stat origin/main...HEAD` shows only the new file (plus the plan-folder
  docs the platform writes under `stories/Q7BS4-2/`).
- Repo gate per `.factory/testing.md`: `pip install -q -e ".[test]" && pytest`
  — must still pass (the change touches no code). Ensure no `CI_FAIL` file
  exists at the repo root.
