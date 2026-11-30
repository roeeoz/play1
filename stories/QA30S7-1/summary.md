# QA30S7-1 — the shared script prints x-line

## Your choice
None.

## Decided differently from what was asked
- **The story's plan folder ships in this MR.** The story says "no other file changes". Taken literally, this MR breaks that, because `stories/QA30S7-1/` will be in it alongside the script. The folder holds this summary, the plan and the build log.
  - **Why it can't be kept out:** the platform commits the folder to the story's work branch, and this repo is also where the factory keeps its records. Earlier stories merged their folders the same way (PLAY3-14, for example).
  - **How the plan treats it:** it reads "no other file" as "no other product file". The build adds nothing beyond the script line and the platform's own documents.
  - **To overrule:** keeping the folder out would need a change to how the platform works, not to this story.

## What changes for people
Running `qa/qa-20261130-s7-shared.sh` prints `x-line` between `shared start` and `shared end`. Nothing else changes.

## Decisions and assumptions
- **Decision:** add the line `echo "x-line"` directly after `echo "shared start"` and change nothing else in the file: same mode and line endings, and the comment stays as it is. The line's text and position come word for word from the story, so there was nothing else to choose between.
- **Assumption, checked in the code:** the script on the target branch `qa-20261130-s7-base` contains `echo "shared start"` exactly once, directly followed by `echo "shared end"`.
- **Assumption, checked in the repo's history:** plan folders reach the target branch when a story merges.

## Removed or switched off
Nothing.

## Data, security and privacy
No data, secrets, network calls or permissions are involved. The change is one `echo` line in a QA script.

## Between repositories
None. Only `roeeoz/play1` changes.

## Risks, and what was not tried
- **Expected merge conflict:** the sibling story QA30S7-2 adds its own line at the same spot in this script. Whichever MR merges second will conflict there, and the person merging it decides the order of the two lines. This story does not try to avoid the conflict.

## Done when
| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s7-shared.sh` | Prints `shared start`, `x-line`, `shared end`, in that order |
| Diff of the script against `qa-20261130-s7-base` | One added line, `echo "x-line"`, and nothing removed |
| Files in the MR | `qa/qa-20261130-s7-shared.sh` and the story's own plan-folder documents only |
