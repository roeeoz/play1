# ITMR-1 — e2e-mr-feedback-1: a greeting script

## Context
The story asks for one new executable bash script, `qa/e2e-mr-feedback-1/greet.sh`, that prints exactly `hello from the factory` and exits 0. Nothing else in the repository's code or tests changes. Target branch: `e2e-mr-feedback-20261203`; work branch: `halo/feat/itmr-1-20261203-083542` (in `/workspace/play1-79db628f23`).

What the repo already has:
- `qa/` holds similar small greeting scripts, committed as mode `100755` with a shebang (for example `qa/s3-hello.sh` uses `printf 'hello\n'`). The new script uses `printf` the same way, with `#!/usr/bin/env bash` as the story requires.
- The repo's layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`) requires any new shell script to be executable and to start with a shebang (rule PLAY-G2). The file must be **under** 200 KB (rule 3).
- `.factory/testing.md`: the only gate is `pip install -e ".[test]" && pytest`, plus CI's `gate` job, which fails if a `CI_FAIL` file exists at the repo root. No linter or formatter is configured.

## Change (single file)
Create `qa/e2e-mr-feedback-1/greet.sh` (a new directory) with this exact content:

```bash
#!/usr/bin/env bash
printf 'hello from the factory\n'
```

That is the whole file: the shebang and one command. It has no comment line, so nothing in it could be read as the documentation the story rules out.

- Use `printf`, as the existing `qa/` scripts do. It writes exactly one line with a trailing newline, and the script exits 0 because that is the status of its last command. No `set -e` or explicit `exit 0` is needed. Both would be harmless.
- Make the file executable and record the mode in git: `chmod 755 qa/e2e-mr-feedback-1/greet.sh`. If the filesystem doesn't keep the mode, also run `git update-index --chmod=+x`. Check that `git ls-files -s` shows `100755`.
- Commit only this file on the work branch, besides the implementation log the build keeps (see below). Reference `ITMR-1` in the commit message.

## Decisions and assumptions (for the MR reviewer)
- **No comment, test or docs added, and no existing file changed:** this follows the story. Nothing in `README.md`, `tests/` or CI changes.
- **Known deviation: the `stories/ITMR-1/` plan folder.** The criterion says "Nothing else in the repository changes". This story's work branch also carries its plan folder: the platform writes `stories/ITMR-1/plan.md` there, and the build keeps `stories/ITMR-1/implementation-log.md` there. play1 is both the target repo and the artifacts repo, so these files will appear in the merge request diff. This is the platform's fixed behaviour, and the build cannot keep them out. Earlier stories' plan folders were merged the same way (for example `stories/PLAY-156/`). Apart from these two factory records, the diff holds only the new script. The build commits nothing else, and the build's own commit touches only `qa/e2e-mr-feedback-1/greet.sh` and the implementation log.

## Verification
From the repo root:
1. `bash qa/e2e-mr-feedback-1/greet.sh; echo "exit=$?"` → prints `hello from the factory`, then `exit=0`.
2. `./qa/e2e-mr-feedback-1/greet.sh | od -c` → output is exactly `hello from the factory\n`, one line.
3. `cat qa/e2e-mr-feedback-1/greet.sh` → exactly the two lines above.
3a. `git ls-files -s qa/e2e-mr-feedback-1/greet.sh` → mode `100755`. `head -1` → `#!/usr/bin/env bash`.
4. `git diff --stat origin/e2e-mr-feedback-20261203...HEAD` → `qa/e2e-mr-feedback-1/greet.sh` is the only file outside `stories/ITMR-1/`. That folder holds the known deviation above.
5. Repo gate: `pip install -q -e ".[test]" && pytest` still passes. No `CI_FAIL` file exists at the root.
