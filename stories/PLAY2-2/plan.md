# PLAY2-2 — QA-20261130-S3 B: farewell script prints `bye s3`

## Context
QA story B in the S3 run. It shows a story that its blocker, PLAY2-1, releases. PLAY2-1 is already merged on `main` (commit `6d9a9cd`, which added `qa/qa-20261130-s3-hello.sh`), and the work branch `halo/feat/play2-2-20261130-101055` was cut from that commit. So the blocker is done and this story can go ahead.

## Change (one new file only)
Add `qa/qa-20261130-s3-bye.sh` in repo `roeeoz/play1`. It mirrors the blocker's script `qa/qa-20261130-s3-hello.sh`:

```sh
#!/bin/sh
# Prints "bye s3"; the QA-20261130-S3 farewell script (PLAY2-2).
printf 'bye s3\n'
```

- Commit it executable (git mode `100755`), the same as the hello script (`git add --chmod=+x` or `chmod +x`).
- The build adds nothing else and modifies or deletes no file. Not tests, CI, README, `pyproject.toml`, or any other `stories/<KEY>/` folder.
- Commit message: `PLAY2-2: QA-20261130-S3 B: farewell script prints bye s3`, ending with the attribution trailer.

## The plan folder is in the merge diff too
In `roeeoz/play1`, the target repo and the artifacts repo are the same repo. The platform commits this story's plan folder (`stories/PLAY2-2/`: plan.md, summary.md, approval.json, implementation-log.md) on the same work branch, and those files merge into `main` with the code.

Checked: the blocker's merge, `6d9a9cd` (#228), added `qa/qa-20261130-s3-hello.sh` plus `stories/PLAY2-1/{approval.json,implementation-log.md,plan.md,summary.md}`. That story had the same "only this one file is added" criterion. Its plan, `stories/PLAY2-1/plan.md`, took the same reading as this one.

The build cannot keep these files out. The platform writes them, and removing them would break traceability back to the ticket.

So the merge request will add more than one file. "Only this one file is added" is read as: exactly one new file in the product tree, plus the platform's records under `stories/PLAY2-2/` and nowhere else. By approving this plan, the developer accepts that reading. If the criterion has to hold literally for the whole merge diff, it needs a platform change, and the build cannot make it. Raise it before approving.

## Verification
1. `bash qa/qa-20261130-s3-bye.sh` prints exactly `bye s3`, and `echo $?` gives `0`.
   Byte check: `bash qa/qa-20261130-s3-bye.sh | od -c` shows `b y e   s 3 \n`.
2. Run `git diff --name-status main...HEAD` with **no path exclusions**, so the full merge diff is checked. Every line must be either:
   - `A qa/qa-20261130-s3-bye.sh`, or
   - an `A`/`M` line under `stories/PLAY2-2/`.

   No other path may appear. That includes any other `stories/<KEY>/` folder, and any `M` or `D` line outside `stories/PLAY2-2/`. One-line check: `git diff --name-only main...HEAD | grep -v '^stories/PLAY2-2/'` must print only `qa/qa-20261130-s3-bye.sh`. Record the full, unfiltered output in the implementation log.
3. `git ls-files -s qa/qa-20261130-s3-bye.sh` shows mode `100755`.
4. Repo gate (`.factory/testing.md`): `pip install -q -e ".[test]" && pytest` still passes. No Python changed, so this only checks for regressions. The repo has no linter or formatter.
