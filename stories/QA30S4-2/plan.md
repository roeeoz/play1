# QA30S4-2 — Greeting script prints hello s4

## Context
Epic QA30S4-1 ("QA greeting scripts") wants tiny shell scripts under `qa/` that a QA engineer runs to prove a delivery end to end. This story adds the single script `qa/qa-20261130-s4-hello.sh` that prints `hello s4`. The epic's house rules apply: no arguments, starts with `set -euo pipefail`, and the **last line printed is exactly `-- qa-s4 --`**. Out of scope: tests, CI changes, any other file.

Repo: `/workspace/play1-79db628f23`, branch `halo/feat/qa30s4-2-20261130-095913` (target `main`). No AGENTS.md/CLAUDE.md; `.factory/testing.md` says the only gate is `pip install -e ".[test]" && pytest` (no shell linting). Existing `qa/s2-hello.sh` shows the bash + `set -euo pipefail` style to follow; other qa scripts are committed with mode 100755.

## Change (one new file)
`qa/qa-20261130-s4-hello.sh`, executable (git mode 100755):

```bash
#!/usr/bin/env bash
set -euo pipefail
# QA30S4-2: prints "hello s4", then the epic's end marker as the last line. Takes no arguments.
printf 'hello s4\n'
printf '%s\n' '-- qa-s4 --'
```

Notes:
- `set -euo pipefail` is the first statement, right after the shebang (the shebang must be line 1 for the script to be directly executable).
- The marker is printed via `printf '%s\n'` so the leading `--` is a data argument, not parsed as a printf option.
- Output is therefore two lines: `hello s4` then `-- qa-s4 --`. The story's "prints `hello s4`" is satisfied by the first line; the house rule requires the marker to be last — both hold together.
- Arguments are ignored (none are read); no other file is touched. The plan-folder docs in `stories/QA30S4-2/` are the platform's, not part of this change.

## Verification
From the repo root:
1. `bash qa/qa-20261130-s4-hello.sh; echo "rc=$?"` → prints `hello s4`, `-- qa-s4 --`, `rc=0`.
2. `diff <(bash qa/qa-20261130-s4-hello.sh) <(printf 'hello s4\n-- qa-s4 --\n')` → no diff (exact bytes).
3. `bash qa/qa-20261130-s4-hello.sh | tail -n1` → exactly `-- qa-s4 --`.
4. `./qa/qa-20261130-s4-hello.sh` runs directly (exec bit); `git ls-files -s qa/qa-20261130-s4-hello.sh` shows `100755`.
5. `sed -n 2p qa/qa-20261130-s4-hello.sh` → `set -euo pipefail`.
6. `git diff --stat main...HEAD -- . ':!stories/'` → only the one new file.
7. Repo gate: `pip install -q -e ".[test]" && pytest` still passes (unchanged code; sanity only).

Commit on the work branch with a message referencing QA30S4-2; push/MR are the platform's.
