# PLAY2-2: farewell script prints `bye s3`

The plan adds one shell script, `qa/qa-20261130-s3-bye.sh`, that prints `bye s3` and exits 0. Nothing else in the repository changes.

## 1. Your choice

None.

## 2. Decided differently from what was asked

- **"Only this one file is added"** (story). The merge request will also add this story's plan records under `stories/PLAY2-2/` (plan, summary, approval, implementation log). In this repository the platform commits them to the same branch as the code, and the build cannot leave them out. The plan reads the criterion as: one new file outside `stories/PLAY2-2/`, and no other file added, changed or deleted. The blocker story PLAY2-1 had the same criterion and the same reading, and was merged with its own `stories/PLAY2-1/` records. If the criterion must hold for the whole merge diff, the platform has to change, and the build cannot do that.

## 3. What changes for people

- A QA engineer can run `bash qa/qa-20261130-s3-bye.sh` and see `bye s3`.
- Nothing changes for users of the Python package, its command-line tool or CI.

## 4. Decisions and assumptions

- **Decision: the script copies the blocker's script.** It has the same `#!/bin/sh` header, a one-line comment and a single `printf 'bye s3\n'`, and it is committed as executable. Reason: it matches `qa/qa-20261130-s3-hello.sh` from PLAY2-1. Not chosen: `echo`, a bash-only header, or a test file. The story asks for one file.
- **Decision: no automated test.** The story allows only one file. CI runs `pytest`, which does not run shell scripts. The output is checked by hand and recorded in the implementation log.
- **Assumption, checked:** the blocker PLAY2-1 is merged on `main`, and this branch starts from that merge.
- **Assumption, checked:** plan records merge into `main` along with the code. PLAY2-1's merge (#228) added four `stories/PLAY2-1/` files beside its script.
- **Assumption, not checked:** "prints `bye s3`" means exactly that text followed by one newline. If a test somewhere needs it without the trailing newline, that test fails.
- **Assumption, not checked:** running under `bash`, as the story says, is enough. Other shells were not tried. The script uses only POSIX `printf`, so they are expected to work.

## 5. Removed or switched off

Nothing.

## 6. Data, security and privacy

No data is stored, read or sent. The script has no input, no network access, no secrets and no dependencies, and it writes one fixed line to standard output.

## 7. Between repositories

One repository, `roeeoz/play1`. PLAY2-1, which this story depends on, is already merged. There are no routes or contracts.

## 8. Risks, and what was not tried

- CI does not run the script, so a later edit that breaks its output would not be caught automatically.
- The script was not run on macOS, Windows or any shell other than `bash`.

## 9. Done when

| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s3-bye.sh` | prints `bye s3` |
| Exit code of that run | `0` |
| Files in the merge diff outside `stories/PLAY2-2/` | only `qa/qa-20261130-s3-bye.sh`, added |
| Files changed or deleted outside `stories/PLAY2-2/` | none |
| File mode of the script in git | `100755` (executable) |
| `pytest` in CI | passes, as before |
