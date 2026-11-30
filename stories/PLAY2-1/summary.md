# PLAY2-1 — QA-20261130-S3 A: greeting script prints `hello s3`

Adds one shell script, `qa/qa-20261130-s3-hello.sh`, that prints `hello s3` and exits 0.

## 1. Your choice

None.

## 2. Decided differently from what was asked

- **Story: "Only this one file is added."** The merge to `main` will also include this story's records under `stories/PLAY2-1/` (plan, summary, build log). In this repo the code and the factory's records share one branch, and every earlier story merged its records with its code (for example PLAY-190 in #207). The plan reads the criterion as: one new file in the product tree, plus records under `stories/PLAY2-1/` and nowhere else. Leaving the records out would break the link from ticket to merge.
- The developer has made no rulings on this story.

## 3. What changes for people

- QA engineers can run `bash qa/qa-20261130-s3-hello.sh` and see `hello s3`. Nothing else changes for users, operators or admins.

## 4. Decisions and assumptions

- **Decision:** the script copies its neighbours in `qa/`: a `#!/bin/sh` line, a one-line comment, and `printf 'hello s3\n'`. It is committed as executable. Not chosen: `echo`, because the neighbouring scripts use `printf`, which prints the same way under every shell.
- **Decision:** no test file and no CI change. The story allows only one added file. Its output is checked by running it, as listed under Done when.
- **Assumption, checked in the code:** the `qa/` folder exists and holds similar scripts. No file named `qa/qa-20261130-s3-hello.sh` exists yet.
- **Assumption, checked in the repo's history:** story records under `stories/<KEY>/` merge into `main` along with the code.
- **Assumption, not checked:** PLAY2-2, which this story blocks, needs only this file path and this exact output. If PLAY2-2 expects something else, such as different text or a different name, PLAY2-2 will need a follow-up change.

## 5. Removed or switched off

Nothing.

## 6. Data, security and privacy

- The script reads no input, stores no data, makes no network calls and holds no secrets. It does not change who can call what.

## 7. Between repositories

- Only `roeeoz/play1` changes. There are no routes or contracts. This story must merge before PLAY2-2, which it blocks.

## 8. Risks, and what was not tried

- Low risk. The repo's `pytest` gate does not run shell scripts, so CI does not check this script's output. The build checks it by running it.
- Not tried: running the script under shells other than `bash`. The story only asks for `bash`.

## 9. Done when

| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s3-hello.sh` | prints exactly `hello s3` |
| exit code of that run | `0` |
| files changed against `main`, outside `stories/PLAY2-1/` | only `qa/qa-20261130-s3-hello.sh`, added |
| repo test gate (`pytest`) | still passes |
