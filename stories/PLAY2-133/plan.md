# PLAY2-133 — QA-20261207-S4: write `qa/qa-20261207-s4.md` with one line "hello s4"

## Context
QA sanity run QA-20261207-S4. The story asks for one new file, `qa/qa-20261207-s4.md`, that holds exactly one line, `hello s4`. No other file may change. The repo is `roeeoz/play1`, on work branch `halo/feat/play2-133-20261207-130631`, with target `main`.

I checked these facts in the checkout at `8f4843be81d1` while planning:
- `qa/qa-20261207-s4.md` does not exist, so this is a creation, not an edit.
- `git check-ignore -v qa/qa-20261207-s4.md` matches nothing (exit 1), so the file will be tracked.
- There is no `CI_FAIL` at the repo root.
- `*.egg-info/`, `.pytest_cache/` and `build/` are all in `.gitignore`.
- The working tree is clean.

If the build finds any of these no longer true, it stops and reports instead of adapting.

## Change
- **Create** `qa/qa-20261207-s4.md` with this exact content:
  ```
  hello s4
  ```
  That is one line, `hello s4`, with one trailing LF. There is nothing else: no heading, no front matter, no blank lines, no CRLF.
- Change, add or delete no other file. Leave existing `qa/` files, source, tests, CI and docs alone.

## Departure from the story: the platform's plan folder
The story says "Touch no other file". The platform commits its own records on this same work branch, in `stories/PLAY2-133/`: `plan.md`, and after the build `implementation-log.md`. The build does not control those writes and cannot keep them off the branch. So the branch diff against `main` will show those files as well as the QA file. Read literally, that does not meet "No other file changes". This plan accepts it as the factory's bookkeeping and does not hide it. The developer is asked to confirm before approving.

## Commit
- Stage only the one path: `git add qa/qa-20261207-s4.md`. Never use `git add -A` or `git add .`.
- Make one commit on the work branch, e.g. `PLAY2-133: add qa/qa-20261207-s4.md ("hello s4")`.
- No push and no merge.

## Verification
1. `cat -A qa/qa-20261207-s4.md` prints exactly `hello s4$`, and `wc -l < qa/qa-20261207-s4.md` prints `1`.
2. `git show --stat --name-status HEAD` lists only `A qa/qa-20261207-s4.md`, with 1 insertion.
3. `git diff --name-status main...HEAD` runs with no exclusions. It should list `qa/qa-20261207-s4.md` plus, at most, the platform's `stories/PLAY2-133/*` records. Report any other path as a failure.
4. Repo test gate (`.factory/testing.md`): `pip install -q -e ".[test]" && pytest` should still pass. Its artefacts are gitignored and are never staged. Afterwards, `git status --short` must show nothing untracked or modified. If a `CI_FAIL` file appears at the root, report it. Do not delete it.
