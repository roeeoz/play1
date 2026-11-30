# PLAY2-8: QA-20261130-S3 C, a script that prints `c s3`

## 1. Your choice

None.

## 2. Decided differently from what was asked

- **Story: "Only this one file is added."** The merge request also adds the platform's own documents for this story in `stories/PLAY2-8/`: this summary, the plan, the build log and the approval record. The platform writes them on the same branch, and they merge with the code. Earlier stories in this repo did the same: PLAY2-1 merged its script together with `stories/PLAY2-1/`. The build adds only the one script and does not remove the platform's files. To have exactly one file merged, the person merging must leave `stories/PLAY2-8/` out.

## 3. What changes for people

QA engineers get a new script, `qa/qa-20261130-s3-c.sh`. Running `bash qa/qa-20261130-s3-c.sh` prints `c s3` and exits 0. Nothing else changes for users, operators or admins.

## 4. Decisions and assumptions

- **Decision:** a POSIX `sh` script that prints `c s3` with `printf`, marked executable. This matches the sibling scripts in `qa/`, such as `qa/qa-20261130-s3-hello.sh`. Not chosen: a bash-specific script, or `echo`, which behaves differently across shells.
- **Decision:** the plan folder is treated as the platform's records, as in earlier stories, so the build leaves it in place (see section 2). Not chosen: having the build delete or move it, which would break the platform's record of the story.
- **Assumption, checked in the repo:** `stories/<story>/` folders merge to `main` along with the code. PLAY2-1 is an example. If this repo wanted them kept off `main`, section 2 would not apply.
- **Assumption, checked in the repo:** the repo's only gate is `pytest`, plus a CI switch that fails when a file named `CI_FAIL` exists at the repo root. Nothing tests or lints shell scripts, so the new script runs through no CI check. The build checks it by running it.

## 5. Removed or switched off

Nothing.

## 6. Data, security and privacy

No data is stored, read or sent. The script takes no input, makes no network calls and has no secrets. It prints a fixed string.

## 7. Between repositories

None. This change is in one repo, `roeeoz/play1`. PLAY2-9 depends on this story, so this one has to land first.

## 8. Risks, and what was not tried

- If the files added are counted strictly, the merge request fails "only this one file" because of `stories/PLAY2-8/` (see section 2).
- Not tried: running the script under shells other than `bash` and `sh`.

## 9. Done when

| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s3-c.sh` | prints exactly `c s3` |
| exit code of that run | `0` |
| files the merge request adds, outside `stories/PLAY2-8/` | only `qa/qa-20261130-s3-c.sh` |
| files it modifies or deletes | none |
| repo gate `pytest` | passes, and no `CI_FAIL` file is added |
