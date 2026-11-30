# PLAY2-8 — QA-20261130-S3 C: script prints `c s3`

## Context
QA wants a trivial shell script `qa/qa-20261130-s3-c.sh` that prints `c s3` and exits 0. It is a testbed story (it blocks PLAY2-9). Done when `bash qa/qa-20261130-s3-c.sh` prints `c s3` and exits 0, and only this one file is added.

## Approach
Add one file, following the sibling scripts' pattern (`qa/qa-20261130-s3-hello.sh`, `qa/s3-a.sh`): POSIX sh shebang, one comment line naming the story, one `printf`.

`qa/qa-20261130-s3-c.sh` (new, mode 100755, like most siblings):
```sh
#!/bin/sh
# Prints "c s3"; the QA-20261130-S3 C script (PLAY2-8).
printf 'c s3\n'
```

- Make the file executable (`chmod +x`, or `git update-index --chmod=+x` after `git add`) and commit it on branch `halo/feat/play2-8-20261130-104429`.
- The build commits no other file: no README, tests or CI edits.

## Platform plan folder: the one exception (developer decision)
The platform writes `stories/PLAY2-8/` (plan.md, summary.md, implementation-log.md, approval.json) on this same branch, and those files merge with the code. This repo already shows it: on `main`, the PLAY2-1 squash commit `6d9a9cd` added `qa/qa-20261130-s3-hello.sh` together with `stories/PLAY2-1/{approval.json,implementation-log.md,plan.md,summary.md}`. Read literally, the merge request will add more than one file. The build cannot prevent that: these files belong to the platform, and the build must not delete or move them. Before merging, the developer decides either to accept the plan folder as factory bookkeeping or to keep it out of the merged change.

## Verification
- `bash qa/qa-20261130-s3-c.sh; echo "exit=$?"` prints `c s3` then `exit=0`.
- `[ "$(bash qa/qa-20261130-s3-c.sh)" = "c s3" ]` succeeds (exact output).
- File check, with no path excluded: `git diff --name-status origin/main...HEAD`. The only allowed result is `A qa/qa-20261130-s3-c.sh`, plus any `stories/PLAY2-8/*` files the platform wrote. Any other added or modified path fails the check and must be removed. Record the full output in implementation-log.md, so the reviewer sees every file the merge request adds, including the platform's.
- Repo gate per `.factory/testing.md`: `pip install -q -e ".[test]" && pytest` stays green (the script does not affect it). No `CI_FAIL` file is added.
