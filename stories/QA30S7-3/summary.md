# QA30S7-3: QA-20261130-S7 Z, a script that prints z

The build adds one script, `qa/qa-20261130-s7-z.sh`. It prints `z` and exits 0. No other repository file is touched.

## 1. Your choice

**Should the merge request carry this story's plan files next to the script?** In this repository, the platform commits `stories/QA30S7-3/plan.md` and `summary.md` (this file) to the same work branch as the code. The build then adds `implementation-log.md` there. The story says "Only this one file is added." Its wording favours one file, but the build cannot deliver one file by itself.
- **Accept the plan files:** the merge request adds four files, the script plus three plan documents. Each story's plan and log stay next to its code. Say "plan files accepted" when you approve, and the build counts the criterion as met, listing the extra paths.
- **Keep them out:** the merge request adds only the script, as the story says. This needs a platform or project setting that puts plan documents somewhere other than this branch, for example a separate artifacts repo. The build cannot make that change itself and waits for it. Until it is in place, the build reports the "one file" criterion as **not met**.

If you say nothing, the build takes the second option and reports the criterion as not met.

## 2. Decided differently from what was asked

None. The plan keeps the story's "only this one file" check as written. It does not filter out the plan files.

## 3. What changes for people

QA runs gain one script: `bash qa/qa-20261130-s7-z.sh` prints `z`. Nothing changes for users, operators or admins of the package.

## 4. Decisions and assumptions

- **Script style:** the script follows its neighbour `qa/qa-20261130-s7-shared.sh` (bash shebang, a comment naming the story, strict mode, `echo "z"`). Not chosen: a bare `#!/bin/sh` with `printf`. Either would work.
- **Executable bit:** the script is made executable, like most scripts in `qa/`. The story runs it with `bash`, so this is only a convenience.
- **Output:** exactly `z` followed by a newline, which is what `echo` prints. Assumed: a trailing newline is acceptable. The story says "prints `z`" and doesn't mention line endings.
- **Plan files are not deleted on the branch:** the platform writes them as the story's approved record. Deleting them would remove that record and would not stop the platform from writing them again.
- **Checked in the code:**
  - The other two S7 stories' work branches each carry a platform commit adding their `plan.md` and `summary.md`, which shows the platform writes plan files to the work branch.
  - `roeeoz/play1` is both the code repo and the repo for plan documents.
  - The work branch currently equals the target branch, so the build starts from an empty diff.
- **Not checked:** whether a platform or project setting exists that could move plan documents off this branch. If none exists, "keep them out" cannot happen in this project.

## 5. Removed or switched off

Nothing.

## 6. Data, security and privacy

No data is stored, read or sent. The script takes no input, makes no network calls and holds no secrets.

## 7. Between repositories

None. One repository, and nothing has to land first.

## 8. Risks, and what was not tried

- The other S7 stories also change `qa/`, but they touch different files, so no merge conflict is expected with this new file. Not checked against their final branches.
- The repository's checks (`pytest`) don't exercise shell scripts, so CI staying green says nothing about this script. The build runs it directly.

## 9. Done when

| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s7-z.sh` | prints `z` |
| Exit code of that run | `0` |
| Files the merge request adds, compared with `qa-20261130-s7-base` | only `qa/qa-20261130-s7-z.sh`, or that file plus the three plan files if you accepted them |
| Other repository files | unchanged |
| `pytest` | still passes |
