# FINL-1 — Hello world bash script in a dedicated folder: plan summary

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. The plan does what the story asks. It also adds one test file, which the story neither asks for nor excludes. See section 4.

## 3. What changes for people
- Developers get a new `hello-world/` folder with one file, `hello.sh`. Running `./hello-world/hello.sh` prints `hello world`.
- Nothing changes for users, operators or admins.

## 4. Decisions and assumptions
**Decisions**
- **No newline at the end of the output.** The script prints exactly the 11 characters `hello world`, with nothing after them. Reason: the story requires the captured output to be exactly that string, with no trailing whitespace. Not chosen: `echo`, which adds a newline. The trade-off is that the shell prompt appears right after the text on the same line.
- **No `CHANGELOG.md`.** The story puts documentation files out of scope, so the plan doesn't add one, even though the repo's own merge-request check asks for one. See section 8.
- **One automated test, `tests/test_hello_world_script.py`.** It checks all four acceptance criteria: exact output bytes, exit code 0, the shebang and executable bit, and that the folder holds only `hello.sh`. It runs in the repo's existing `pytest` check. Reason: without it, CI never verifies the script. It is not an extra script and does not change CI. Not chosen: relying on a manual run alone.
- **The script is stored as executable in git.** That way it runs right after a fresh clone, with no `chmod` step.

**Assumptions**
- Checked in the code: no `hello-world/` folder exists yet, and nothing else needs to change for the new folder.
- Checked in the code: the repo's only automated check is `pytest`. There is no linter or formatter, so the new test is the only automated check on this change.
- Not checked: machines that run the script have bash at `/bin/bash`. The story requires this exact shebang. On a system without it, the script won't run directly.

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
No data is stored or read, and nothing is called. The script makes no network calls and handles no secrets. No new dependencies are added; the test uses only Python's standard library.

## 7. Between repositories
None. The change is in `play1` only.

## 8. Risks, and what was not tried
- **The repo's merge-request check will flag this PR.** The repo's layout check reports a blocker (`PLAY-G4`) on any PR that doesn't add a line to `CHANGELOG.md`, and this one won't, because the story excludes documentation files. To satisfy the check, a reviewer can ask for a one-line root `CHANGELOG.md` entry. That file would sit at the repo root, so the `hello-world/` folder would still hold only `hello.sh`.
- **Output without a newline.** Any tool or person expecting newline-terminated output will see the text run into the next prompt or line. This follows the story's wording.

## 9. Done when
| Check | Expected |
|---|---|
| Run `./hello-world/hello.sh` | Prints `hello world`, exit code 0 |
| Inspect the output bytes | Exactly `hello world`: 11 bytes, no newline, no other lines, nothing on stderr |
| List `hello-world/` | Only `hello.sh` |
| First line of `hello.sh` | `#!/bin/bash` |
| File mode in git | Executable (`100755`) |
| Repo `pytest` suite in CI | Green, including the new test |
