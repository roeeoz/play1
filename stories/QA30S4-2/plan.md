# QA30S4-2 — Greeting script prints hello s4

## Context
Epic QA30S4-1 ("QA greeting scripts") wants tiny shell scripts under `qa/` that a QA engineer runs to prove a delivery end to end. This story adds the single script `qa/qa-20261130-s4-hello.sh` that prints `hello s4`. The epic's house rules apply: no arguments, the script **starts with `set -euo pipefail`**, and the **last line printed is exactly `-- qa-s4 --`**. Out of scope: tests, CI changes, any other file. The developer additionally asked: "Add a comment as the script's second line: `# QA-20261130-S4`."

Repo: `/workspace/play1-79db628f23`, branch `halo/feat/qa30s4-2-20261130-095913` (target `main`). No AGENTS.md/CLAUDE.md; `.factory/testing.md` says the only gate is `pip install -e ".[test]" && pytest` (no shell linting, nothing looks at `qa/`).

## Change (one new file)
`qa/qa-20261130-s4-hello.sh`, **exactly these lines**, no shebang, committed non-executable (git mode 100644):

```bash
set -euo pipefail
# QA-20261130-S4
# QA30S4-2: prints "hello s4", then the epic's end marker as the last line. Takes no arguments; run with: bash qa/qa-20261130-s4-hello.sh
printf 'hello s4\n'
printf '%s\n' '-- qa-s4 --'
```

Why no shebang (resolves a conflict, do not "fix" it):
- The house rule says the script *starts with* `set -euo pipefail`, and the developer wants the comment as the *second line*. With a shebang on line 1, the only way to place the comment on line 2 pushes `set` to line 3, and the script no longer literally starts with `set`.
- Dropping the shebang satisfies both literally: line 1 `set -euo pipefail`, line 2 `# QA-20261130-S4`.
- Nothing required is lost: the story's done-when runs the script as `bash qa/qa-20261130-s4-hello.sh`, which needs no shebang and no exec bit.
- Mode 100644 (not 100755 like sibling qa scripts), so the file doesn't claim it can be run directly as `./qa/...`. It can only be run as `bash qa/...`.

Other notes:
- The marker is printed via `printf '%s\n'` so the leading `--` is a data argument, not parsed as a printf option.
- Output is two lines: `hello s4` then `-- qa-s4 --`. The story's "prints `hello s4`" is the first line; the house rule requires the marker to be last.
- No arguments are read. No other file is touched; the plan-folder docs in `stories/QA30S4-2/` are the platform's.

## Verification
From the repo root:
1. `bash qa/qa-20261130-s4-hello.sh; echo "rc=$?"` → `hello s4`, `-- qa-s4 --`, `rc=0`.
2. `diff <(bash qa/qa-20261130-s4-hello.sh) <(printf 'hello s4\n-- qa-s4 --\n')` → no diff (exact bytes).
3. `bash qa/qa-20261130-s4-hello.sh | tail -n1` → exactly `-- qa-s4 --`.
4. `sed -n 1p qa/qa-20261130-s4-hello.sh` → exactly `set -euo pipefail`; `sed -n 2p` → exactly `# QA-20261130-S4`.
5. `git ls-files -s qa/qa-20261130-s4-hello.sh` → mode `100644`.
6. `git diff --stat main...HEAD -- . ':!stories/'` → only the one new file.
7. Repo gate: `pip install -q -e ".[test]" && pytest` still passes (sanity only; no code it covers changes).

Commit on the work branch with a message referencing QA30S4-2; push/MR are the platform's.
