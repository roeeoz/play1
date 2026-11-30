# QA30S7-1 — the shared script prints x-line

## Context
Story QA30S7-1 asks for one line, `echo "x-line"`, in `qa/qa-20261130-s7-shared.sh` directly after `echo "shared start"`. The file exists on the target branch `qa-20261130-s7-base` and on the work branch `halo/feat/qa30s7-1-20261130-095738` (commit `5d7da5b`). Its current content:

```bash
#!/usr/bin/env bash
# QA-20261130-S7 shared script: two stories each add one line below "shared start".
set -euo pipefail
echo "shared start"
echo "shared end"
```

The file is mode 100644 and ends in LF. A sibling story (QA30S7-2, branch `halo/feat/qa30s7-2-...`) adds its own line at the same spot. Any merge conflict between them is for the people who merge to resolve. This story does not touch it.

## Change
In `qa/qa-20261130-s7-shared.sh` only, insert one new line between line 4 (`echo "shared start"`) and line 5 (`echo "shared end"`):

```bash
echo "x-line"
```

Result:
```bash
#!/usr/bin/env bash
# QA-20261130-S7 shared script: two stories each add one line below "shared start".
set -euo pipefail
echo "shared start"
echo "x-line"
echo "shared end"
```

Keep everything else as it is: the comment, the file mode, the LF line endings and the trailing newline. Do not change any other file in the repo.

## Verification
- `bash qa/qa-20261130-s7-shared.sh` prints exactly `shared start`, `x-line`, `shared end`, in that order.
- Run `git diff --name-status origin/qa-20261130-s7-base...HEAD` with no exclusions. The diff may contain only:
  - `M qa/qa-20261130-s7-shared.sh`, and
  - files in the story's plan folder `stories/QA30S7-1/` (`plan.md`, `summary.md`, `implementation-log.md`).

  Any other path means the build failed this check.
- `git diff origin/qa-20261130-s7-base...HEAD -- qa/qa-20261130-s7-shared.sh` shows exactly one `+echo "x-line"` line and no `-` lines.

## Known departure: the plan folder lands in the MR
The story's second criterion says "no other file changes". Taken literally, the MR breaks it, because the plan folder lands in the MR too:
- This repo is both the target repo and the artifacts repo.
- The platform commits the plan folder on this same work branch.
- Merged stories carry their folders onto the base branch. For example, `815f553` (PLAY3-14) added `stories/PLAY3-14/*` alongside the code.

The build cannot keep the folder out. Deleting or rewriting the platform's documents is outside the story's scope, and the build is the one that keeps `implementation-log.md`. So the build adds no other file, in that folder or anywhere else, and leaves the folder as the platform writes it.

**For the developer:** approving this plan means you accept the plan folder in the MR as the factory's standard record, and you read "no other file changes" as covering the repo's product files. If you don't accept that, raise it before approval. Removing the folder from the MR would need a change on the platform side.
- Commit on the work branch with message `QA30S7-1: the shared script prints x-line`. The platform handles the push and the MR.
