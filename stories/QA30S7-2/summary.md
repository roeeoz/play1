# QA30S7-2: the shared script prints `y-line`

The plan adds one line, `echo "y-line"`, to `qa/qa-20261130-s7-shared.sh`, directly after `echo "shared start"`. Nothing else in the script changes.

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. The story says "no other file changes". The code change keeps to that: it touches only the script. The branch also carries this story's plan folder (`stories/QA30S7-2/`: the plan, this summary and the build's log). The platform keeps that folder for every story, and it is not part of the code change. See section 4.

## 3. What changes for people
When someone runs the script, it prints `y-line` on the line after `shared start`. Nothing else changes for users, operators or admins.

## 4. Decisions and assumptions
- **Decision: keep the code change and the story's record apart.** The code commit contains only the script. The build's implementation log goes in its own commit under `stories/QA30S7-2/`, the way earlier stories' plan folders (for example `stories/FINS-1`) were committed. Not chosen: leaving the log off the branch, which would lose the build record the platform keeps for each story.
- **Decision: if another story's line has already landed below `shared start` on the target branch, the build rebases onto it first and keeps that line.** `y-line` still goes directly under `shared start`, above the other line. Not chosen: overwriting or reordering lines from other stories.
- **Assumption, checked in the code:** today the script on the target branch `qa-20261130-s7-base` has only `shared start` and `shared end`, and the work branch starts from the same commit.
- **Assumption, checked in the code:** the other story editing this script, QA30S7-1, has not changed anything yet. If it lands first, the order above applies. If it lands after this one, its merge has to keep `y-line`, which a person handles at merge time.
- **Assumption, checked:** the repo has no shell formatter or linter to run. The only check beyond running the script is a bash syntax check (`bash -n`).

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
No data is stored, no access changes and no secrets are involved. The new line prints a fixed string.

## 7. Between repositories
None. Only `roeeoz/play1` changes. Nothing has to land first.

## 8. Risks, and what was not tried
- **Merge conflict:** QA30S7-1 adds a line at the same spot, and the script's header comment says this is intended as a conflict check. Whichever story merges second will conflict on that line. The person merging it resolves the conflict by keeping both lines, with `y-line` directly under `shared start`.
- **Not tried:** the script has not been run while planning. The build runs it.

## 9. Done when
| Check | Expected |
|---|---|
| Run `bash qa/qa-20261130-s7-shared.sh` | `y-line` is printed on the line right after `shared start` |
| The script compared with the target branch | exactly one line added, none removed or changed |
| The code change compared with the target branch, leaving out `stories/QA30S7-2/` | only `qa/qa-20261130-s7-shared.sh` changes |
| `bash -n` on the script | passes |
