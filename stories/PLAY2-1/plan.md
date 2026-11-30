# PLAY2-1 — QA-20261130-S3 A: greeting script prints `hello s3`

## Context
QA run 2026-11-30 S3 needs one harmless change to ship: a shell script that prints `hello s3`. PLAY2-1 blocks PLAY2-2, so later stories may depend on this file path and output.

Repo: `roeeoz/play1`, branch `halo/feat/play2-1-20261130-095815`, target `main`.

## Existing pattern to follow
Sibling scripts in `qa/` (e.g. `qa/s3-hello.sh`, `qa/s3-a.sh`) use the same shape:
```sh
#!/bin/sh
# <one-line purpose>
printf '<text>\n'
```
They are committed executable (mode 755).

## Change (one new file only)
Create `qa/qa-20261130-s3-hello.sh`:
```sh
#!/bin/sh
# Prints "hello s3"; the QA-20261130-S3 greeting script (PLAY2-1).
printf 'hello s3\n'
```
- Mark it executable (`chmod +x`, so git records mode 100755), like its siblings.
- Change no other file in the repo: no README, test or CI edits.

## Platform story records in the same merge (developer to confirm)
In `roeeoz/play1`, the target repo and the artifacts repo are the same repo. The platform commits this story's plan folder (`stories/PLAY2-1/`: plan.md, summary.md, implementation-log.md) on the same work branch, and those files merge into `main` with the code. Past stories show this. For example, #207 (PLAY-190) merged `qa/s2-hello.sh` and `qa/s2-hello-test.sh` together with `stories/PLAY-190/*`.

The build cannot leave these files out: the platform writes them, and removing them would break traceability. When the developer approves this plan, they also accept that "only this one file is added" covers the delivered change: one new file in the product tree, plus the platform's records under `stories/PLAY2-1/` and nowhere else.

## Verification
1. `bash qa/qa-20261130-s3-hello.sh; echo "exit=$?"` → prints exactly `hello s3`, then `exit=0`.
2. `[ "$(bash qa/qa-20261130-s3-hello.sh)" = "hello s3" ]` is true (exact output, no extra whitespace).
3. Run `git diff --name-status main...HEAD` with no path exclusions, so the full merge diff is checked. Every line must be either `A qa/qa-20261130-s3-hello.sh` or an `A`/`M` line under `stories/PLAY2-1/`. Exactly one file may sit outside `stories/PLAY2-1/`: that script. Nothing may be modified or deleted outside the plan folder, and nothing may change under any other `stories/<KEY>/` folder. A one-line check: `git diff --name-only main...HEAD | grep -v '^stories/PLAY2-1/'` must print only `qa/qa-20261130-s3-hello.sh`.
4. Repo gate (`.factory/testing.md`): `pip install -q -e ".[test]" && pytest` still passes. The change touches no Python, so this only checks for regressions.
