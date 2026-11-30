# QA30S7-2 — the shared script prints `y-line`

## Context
Story QA30S7-2 asks for one new line, `echo "y-line"`, in `qa/qa-20261130-s7-shared.sh`, placed directly after `echo "shared start"`. A sibling story (QA30S7-1, branch `halo/feat/qa30s7-1-20261130-095738`) adds its own line at the same spot. That is the conflict check the script's header comment describes. Lines added by other stories must stay.

The current state, checked in the checkout:
- The work branch `halo/feat/qa30s7-2-20261130-095801` and the target branch `origin/qa-20261130-s7-base` are both at `5d7da5b`. The script is identical on both:
  ```bash
  #!/usr/bin/env bash
  # QA-20261130-S7 shared script: two stories each add one line below "shared start".
  set -euo pipefail
  echo "shared start"
  echo "shared end"
  ```
- The sibling branch has no changes yet compared with the target branch.
- The repo has no AGENTS.md, CLAUDE.md or `.factory/memory/`.

## Change (one file, one line)
File: `qa/qa-20261130-s7-shared.sh`

1. Before editing, check the target branch again with `git fetch` and `git show origin/qa-20261130-s7-base:qa/qa-20261130-s7-shared.sh`. If another story's line has landed there, rebase the work branch onto the target branch first so that line is kept. Do not remove or reorder any existing line.
2. Insert `echo "y-line"` as a new line immediately after `echo "shared start"`. Keep the file's existing style: no indentation, double quotes, LF endings, final newline.

The expected result on the current base:
```bash
#!/usr/bin/env bash
# QA-20261130-S7 shared script: two stories each add one line below "shared start".
set -euo pipefail
echo "shared start"
echo "y-line"
echo "shared end"
```
If the sibling's line is already on the base, `y-line` still goes directly under `shared start`, above the sibling's line.

## Verification
- `bash qa/qa-20261130-s7-shared.sh` prints `y-line` on the line right after `shared start`. Check this with `bash qa/qa-20261130-s7-shared.sh | grep -A1 '^shared start$'`, which should show `y-line` second.
- `git diff origin/qa-20261130-s7-base --stat -- . ':(exclude)stories/QA30S7-2'` lists only `qa/qa-20261130-s7-shared.sh`, with 1 insertion and 0 deletions. The code commit on its own (`git show --stat <code-commit>`) touches only that file.
- `bash -n qa/qa-20261130-s7-shared.sh` passes. The repo has no formatter or linter for shell scripts.

## Scope: the code change versus the plan folder
The story's rule "no other file changes" applies to the code change, so the code commit touches only `qa/qa-20261130-s7-shared.sh`.

The plan folder `stories/QA30S7-2/` is the platform's record of the story, not part of the code change. The platform writes `plan.md` and `summary.md` there on this same work branch, the way earlier stories' folders such as `stories/FINS-1` were committed. The build adds `implementation-log.md` there. Keep the plan folder out of the code commit.

## Commits
1. Code commit: `QA30S7-2: shared script prints y-line`. Stage only `qa/qa-20261130-s7-shared.sh`.
2. Log commit: `docs(stories/QA30S7-2): implementation log`. Stage only `stories/QA30S7-2/implementation-log.md`.

Both commits end with the attribution trailer. Do not push. The platform pushes the branch and opens the merge request against `qa-20261130-s7-base`.
