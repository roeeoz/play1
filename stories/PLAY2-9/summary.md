# PLAY2-9 — QA-20261130-S3 D: script prints `d s3`

Adds one QA script, `qa/qa-20261130-s3-d.sh`, which prints `d s3` and exits 0.

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. The plan does what the story asks.

## 3. What changes for people
QA engineers get a new script. `bash qa/qa-20261130-s3-d.sh` prints `d s3`. Nothing else changes for users, operators or admins.

## 4. Decisions and assumptions
- **Decision:** the script copies the layout of the existing C script from PLAY2-8, `qa/qa-20261130-s3-c.sh`: a POSIX `sh` shebang line, a one-line comment naming the ticket, and `printf 'd s3\n'`. Reason: the QA scripts stay consistent. Not chosen: a bash-only script, or `echo`.
- **Decision:** the file is marked executable. Reason: it can then also be run directly. The story's check runs it with `bash`, so this does not affect that check.
- **Assumption (checked in the code):** the `qa/` folder already exists, and no file is named `qa-20261130-s3-d.sh` yet. Nothing is overwritten.
- **Assumption (not checked):** "prints `d s3`" means exactly that text plus one trailing newline, the same as the sibling scripts. If an exact comparison without the newline is expected, the check will fail and the newline has to go.
- **Assumption (not checked):** the dependency on PLAY2-8 only orders the two stories. The C script is already on this branch, and the D script does not call it or rely on it.

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
The script stores no data and reads no input, secrets or network. It only prints a fixed string.

## 7. Between repositories
Only `roeeoz/play1` changes. There are no routes or contracts, and nothing has to land first.

## 8. Risks, and what was not tried
- Low risk. The script is a new standalone file that nothing else calls.
- Not tried: running the script. The build does that.
- The plan folder `stories/PLAY2-9/` is also on the branch. The platform writes it, and it is not counted against "only this one file".

## 9. Done when
| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s3-d.sh` | prints `d s3` |
| exit code of that run | `0` |
| files changed against `main`, not counting `stories/PLAY2-9/` | only `qa/qa-20261130-s3-d.sh`, added |
