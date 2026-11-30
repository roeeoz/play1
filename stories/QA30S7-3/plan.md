# QA30S7-3 — QA-20261130-S7 Z: script prints z

## Context
Story QA30S7-3 asks for one new script, `qa/qa-20261130-s7-z.sh`, that prints `z` and exits 0. It is done when `bash qa/qa-20261130-s7-z.sh` prints `z` and this is the only file the change adds. Repo: `roeeoz/play1`. Work branch: `halo/feat/qa30s7-3-20261130-095929`. Target branch: `qa-20261130-s7-base`.

## Change (one file, nothing else)
Create `qa/qa-20261130-s7-z.sh`, following the style of its neighbour `qa/qa-20261130-s7-shared.sh`:

```bash
#!/usr/bin/env bash
# QA-20261130-S7 (QA30S7-3): prints "z" and exits 0.
set -euo pipefail
echo "z"
```

- Make it executable (`chmod +x`, so git records mode 100755), the same as most other `qa/*.sh` scripts. The story runs it with `bash`, so the mode is a convenience only.
- The script ends after `echo`, so it exits 0.
- Do not change any other file: no tests, no README, no CI, and do not touch `qa/qa-20261130-s7-shared.sh`, which belongs to a separate conflict-check story.
- Commit on the work branch with a message that references QA30S7-3. The platform handles the push and the merge request.

## Open point for the approver: plan-folder files share the branch
Checked in the checkout: `roeeoz/play1` is both the target repo and the artifacts repo. The sibling stories' work branches (`origin/halo/feat/qa30s7-1-…`, `origin/halo/feat/qa30s7-2-…`) each carry a platform commit, `docs(QA30S7-n): plan`, that adds `stories/QA30S7-n/plan.md` and `summary.md`. This story's branch will get the same: `stories/QA30S7-3/plan.md`, `summary.md`, and after the build `implementation-log.md`. Those files will appear in the merge request diff against `qa-20261130-s7-base`. Read strictly, that conflicts with "Only this one file is added."
- The build will not delete or rewrite those files. The platform writes them, and they are the approved record of this story. Removing them would bypass that record.
- The build adds no other file of its own: no tests, no docs, no CI.
- **Decision needed before approval:** do you accept `stories/QA30S7-3/plan.md`, `summary.md` and `implementation-log.md` in this MR next to the script? If you do, say so in the approval. If you don't, those files have to be kept off this branch by a platform or project setting, for example a separate artifacts repo, and the build waits for that. Deleting them on the branch would not help: the platform writes `plan.md` and `summary.md` (its context says it "writes there from the planning session's own plan"), and the build is expected to keep `implementation-log.md` in the same folder.
- With no explicit acceptance, verification step 3 stays strict and reports the criterion as not met (see below).

## Verification
1. `bash qa/qa-20261130-s7-z.sh; echo "rc=$?"` prints exactly `z`, then `rc=0`.
2. `bash qa/qa-20261130-s7-z.sh | od -c` shows `z \n`.
3. **Strict check of "Only this one file is added."** Run `git diff --name-status origin/qa-20261130-s7-base...HEAD` with no path filter. The base exists only as `origin/qa-20261130-s7-base`. The check passes only if the output is exactly one line: `A	qa/qa-20261130-s7-z.sh`. Any other path fails it, the plan-folder files included. On a failure, the implementation log and run summary record the criterion as **not met**, list every extra path, and point to the open point above. The build does not report the story as done. The one exception is a developer who explicitly accepts the plan-folder paths when approving this plan. In that case the summary quotes that acceptance and still lists the extra paths. Without it, the build does not treat the criterion as satisfied.
4. Repo gate (from `.factory/testing.md`): `pip install -q -e ".[test]" && pytest` still passes. The change doesn't touch the Python package, so this is only a regression check.
