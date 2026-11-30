# QA30S4-2 — Greeting script prints hello s4: plan summary

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. The plan does what the story, the PRD and the developer asked. Two points to read carefully:
- **Two lines of output.** The story says the script "prints `hello s4`", and the epic's house rule says the last line must be exactly `-- qa-s4 --`. The script prints both, `hello s4` and then `-- qa-s4 --`, not `hello s4` alone.
- **No `#!` line at the top.** The other scripts in `qa/` start with a `#!` line, which says which shell runs the file. This one does not, so that both the house rule and the developer's request hold exactly as written (see section 4).

Developer ruled: the script's second line is the comment `# QA-20261130-S4`.

## 3. What changes for people
- A QA engineer runs `bash qa/qa-20261130-s4-hello.sh`. It prints `hello s4`, then `-- qa-s4 --`, and exits 0.
- The script can't be started on its own as `./qa/qa-20261130-s4-hello.sh`, which the other `qa/` scripts allow. It is run with `bash` in front, the way the story runs it.
- Nothing changes for users, operators or admins. No app code, configuration or CI changes.

## 4. Decisions and assumptions
**Decisions**
- **(Developer) Line 2 is the comment `# QA-20261130-S4`.**
- **Line 1 is `set -euo pipefail`, and there is no `#!` line.** The house rule says the script starts with `set -euo pipefail`, and the developer wants the comment on line 2. A `#!` line has to be line 1, so keeping one would push `set` to line 3, and the script would no longer start with it. Without the `#!` line, both instructions hold literally. Not chosen: keeping the `#!` line and reading "starts with" as "the first command" (that bends the house rule, and nobody said it could be bent), or putting the comment on line 3 (that bends the developer's instruction).
- **The file is not marked executable,** unlike the other `qa/` scripts. Without a `#!` line, running it directly isn't reliable, so the file doesn't claim it can be.
- **The end marker is printed in a way `printf` can't mistake for one of its own options.** The marker starts with `--`, which `printf` could otherwise read as an option. The output is the same.
- **Arguments:** the script reads none. If someone passes arguments, they are ignored rather than rejected. Not chosen: failing when arguments are given, because the house rule only says the script takes none.
- **No test file is added,** because the epic rules tests out of scope and the story allows only this one file.

**Assumptions**
- Checked in the code: the repo's only CI gate is `pytest` plus a `CI_FAIL` switch, and neither looks at `qa/`. Adding the script can't break CI.
- Checked in the code: no file at `qa/qa-20261130-s4-hello.sh` exists yet.
- Not checked: nothing a QA engineer uses runs `qa/` scripts directly (`./...`) instead of through `bash`. If something does, it fails or runs the file with the wrong shell for this script, and would need to call `bash qa/qa-20261130-s4-hello.sh`, as the story does.
- Assumed: "starts with `set -euo pipefail`" means line 1 of the file is that line. That's the plain reading, and the plan meets it exactly.
- Assumed: "prints `hello s4`" means `hello s4` is the script's own output, with the epic's marker after it, not that `hello s4` must be the only line. If exactly one line were required, the story and the house rule would conflict, and the house rule was followed.

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
- The script stores, reads and sends no data. It makes no network calls, uses no secrets and asks for no extra permissions.
- Anyone with a checkout can run it, and all it does is print two fixed lines.

## 7. Between repositories
None. One repository (`roeeoz/play1`), no contracts or routes, nothing has to land first.

## 8. Risks, and what was not tried
- Low risk: a new, isolated script that nothing else calls.
- The one inconsistency with the other `qa/` scripts is the missing `#!` line and executable bit (see section 4). If the team would rather keep the `#!` line and accept `set` on line 3, overrule that decision.
- Not tried: a shell linter. The repo doesn't configure one, and adding one would be a CI change, which is out of scope. Some linters would warn about the missing `#!` line.

## 9. Done when
| Check | Expected |
|---|---|
| `bash qa/qa-20261130-s4-hello.sh` | prints `hello s4`, then `-- qa-s4 --`, and exits 0 |
| Last line of the output | exactly `-- qa-s4 --` |
| Line 1 of the file | exactly `set -euo pipefail` |
| Line 2 of the file | exactly `# QA-20261130-S4` |
| The file's mode in git | not executable (644) |
| The change against `main`, outside the plan folder | exactly one added file: `qa/qa-20261130-s4-hello.sh` |
| The repo's `pytest` gate | still passes |
