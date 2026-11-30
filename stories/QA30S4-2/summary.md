# QA30S4-2 — Greeting script prints hello s4: plan summary

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. One point to read carefully: the story says the script "prints `hello s4`", and the epic's house rules say the last line must be exactly `-- qa-s4 --`. The plan does both, so the script prints two lines: `hello s4`, then `-- qa-s4 --`. It does not print `hello s4` alone.

## 3. What changes for people
- A QA engineer can run `bash qa/qa-20261130-s4-hello.sh`. It prints `hello s4`, then `-- qa-s4 --`, and exits 0.
- Nothing changes for users, operators or admins. No app code, configuration or CI changes.

## 4. Decisions and assumptions
**Decisions**
- **Bash, with `set -euo pipefail` right after the `#!/usr/bin/env bash` line.** The house rule says the script starts with `set -euo pipefail`. The `#!` line has to come first or the script can't be run directly, so `set` is the first statement. This matches the existing `qa/s2-hello.sh`. Not chosen: `#!/bin/sh` like some older qa scripts, because plain `sh` doesn't support `pipefail`.
- **The end marker is printed in a way `printf` can't mistake for one of its own options.** The marker starts with `--`, which `printf` could otherwise read as an option. The output is the same either way.
- **The file is committed as executable,** like every other script in `qa/`, so `./qa/qa-20261130-s4-hello.sh` also works.
- **Arguments:** the script reads none. If someone passes arguments, they are ignored rather than rejected. Not chosen: failing when arguments are given, because the house rule only says the script takes none.
- **No test file is added,** because the epic rules tests out of scope and the story allows only this one file.

**Assumptions**
- Checked in the code: the repo's only CI gate is `pytest` plus a `CI_FAIL` switch, and neither looks at `qa/`. Adding the script can't break CI.
- Checked in the code: no file at `qa/qa-20261130-s4-hello.sh` exists yet.
- Not checked: the QA machine has bash at `/usr/bin/env bash`. If it doesn't, running `./qa/...` directly fails, but `bash qa/...` (the form in the story) still works wherever bash is installed.
- Assumed: the story's "prints `hello s4`" means `hello s4` is the script's own output, with the epic's marker after it, and not that `hello s4` must be the only line. If a reader needs exactly one line, the house rule and the story conflict, and the house rule was followed.

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
- The script stores, reads and sends no data. It makes no network calls, uses no secrets and asks for no extra permissions.
- Anyone with a checkout can run it, and all it does is print two fixed lines.

## 7. Between repositories
None. One repository (`roeeoz/play1`), no contracts or routes, nothing has to land first.

## 8. Risks, and what was not tried
- Low risk: a new, isolated script that nothing else calls.
- Not tried: a shell linter. The repo doesn't configure one, and adding one would be a CI change, which is out of scope.

## 9. Done when
| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s4-hello.sh` | prints `hello s4`, then `-- qa-s4 --`, and exits 0 |
| Last line of the output | exactly `-- qa-s4 --` |
| First statement after the `#!` line | `set -euo pipefail` |
| `./qa/qa-20261130-s4-hello.sh` | runs directly (the file is executable) |
| The change against `main`, outside the plan folder | exactly one added file: `qa/qa-20261130-s4-hello.sh` |
| The repo's `pytest` gate | still passes |
