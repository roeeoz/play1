# QA30S4-2 — Greeting script prints hello s4: implementation log

## What was done
Added one file, `qa/qa-20261130-s4-hello.sh` (commit `312cd63`). Its content matches the approved plan line for line:

```bash
set -euo pipefail
# QA-20261130-S4
# QA30S4-2: prints "hello s4", then the epic's end marker as the last line. Takes no arguments; run with: bash qa/qa-20261130-s4-hello.sh
printf 'hello s4\n'
printf '%s\n' '-- qa-s4 --'
```

The plan was followed with no departures:
- There is no `#!` line. This puts `set -euo pipefail` on line 1 and the developer's `# QA-20261130-S4` comment on line 2.
- The git mode is `100644`, so the file is not executable. It is run as `bash qa/qa-20261130-s4-hello.sh`.
- The script prints two lines. `hello s4` comes first, then the epic's required end marker `-- qa-s4 --`.

## Checks run (from the repo root)
| Check | Result |
|---|---|
| `bash qa/qa-20261130-s4-hello.sh; echo rc=$?` | `hello s4`, `-- qa-s4 --`, `rc=0` |
| `diff` of the output against `printf 'hello s4\n-- qa-s4 --\n'` | identical bytes |
| `… \| tail -n1` | `-- qa-s4 --` |
| Line 1 / line 2 of the file | `set -euo pipefail` / `# QA-20261130-S4` |
| `git ls-files -s` | mode `100644` |
| Run with stray arguments (`extra arg`) | same output, rc 0. Arguments are ignored, as the plan says |
| Diff against `main` outside `stories/` | one added file, 5 lines |
| Repo gate: `pip install -e ".[test]" && pytest` (Python 3.12.15, in the turn's virtualenv) | 159 passed |

Install and test leftovers (`*.egg-info`, `__pycache__`, `.pytest_cache`) were removed from the checkout.

## Not verified
- No shell linter was run, because the repository doesn't configure one. Some linters would warn about the missing `#!` line, which was left out on purpose.
- I did not check whether any QA tooling runs `qa/` scripts directly (`./…`). This script needs to be called with `bash`.

## Review fix: `# reviewed` comment (commit `2da46af`)
A comment on the merge request asked to "add a third comment line to the script: `# reviewed`". The script already had two comment lines (lines 2 and 3). I added `# reviewed` as the third, on line 4, after them. That keeps line 1 (`set -euo pipefail`) and line 2 (`# QA-20261130-S4`) where the plan and the developer put them. The file is now 6 lines and is still mode `100644`.

Checks run again:
- `bash qa/qa-20261130-s4-hello.sh` prints `hello s4`, then `-- qa-s4 --`, and exits 0. The output is the same bytes as before.
- `git diff --stat origin/main...HEAD` outside `stories/` shows one added file. The local `main` ref is stale and also shows `qa/qa-20261130-s3-hello.sh`. That file came in through the merge from main, not from this story.
- `pytest`: 159 passed.
