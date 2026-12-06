# PLAY-196 — e2e-stop-at-ci-20261206: a script prints "stop at ci"

## Context
Test story for the factory's "Stop at the CI step". It delivers a minimal bash
script, `e2e-stop-at-ci/hello.sh`, that prints exactly `stop at ci`. The story says
"Delete after the test". This change only adds the script. Deleting it later is a
separate change that a person makes, and it means deleting only the folder
`e2e-stop-at-ci/`, because nothing else references it.

Repo: `roeeoz/play1`, branch `halo/feat/play-196-20261206-091950`, target `main`.
The repo has no CLAUDE.md or AGENTS.md. `.factory/testing.md` says the only gate is
`pip install -e ".[test]" && pytest`. There is no linter or formatter. The CI `gate`
job fails only if a `CI_FAIL` file exists at the repo root, so the build must not create one.

## Pattern reused
`hello-world/hello.sh` is the same kind of script: a `#!/bin/bash` shebang, one
`echo`, and mode 755.

## Change (the only one)
**New `e2e-stop-at-ci/hello.sh`**. Its content is exactly:
```bash
#!/bin/bash
echo "stop at ci"
```
Set the executable bit with `chmod +x`. Commit it with git mode `100755` and check
with `git ls-files -s e2e-stop-at-ci/hello.sh`. Put no other file in the folder:
no README, no `.gitkeep`, and no other dotfile (AC 2).

No other file changes: no new test, no README, no CI change and no `pyproject.toml` change.

## Decisions and assumptions
- **No pytest test is added.** The story asks only for the script, and neither AC
  mentions a test. The existing `pytest` gate passes without one. Leaving the test out
  also keeps the later deletion to a single folder: a test in `tests/` would fail as
  soon as the folder was deleted. The ACs are checked by the commands under
  Verification, and the build records their output in its implementation log.
- **What "prints exactly" means:** the output is `stop at ci` followed by the single
  newline that `echo` adds. This is ordinary output for a shell line and matches the
  existing `hello-world/hello.sh`, whose test expects `"hello world\n"`. If a reader
  wants no trailing newline, the only change is `printf 'stop at ci'` in place of the `echo`.

## Verification
1. `./e2e-stop-at-ci/hello.sh; echo "rc=$?"` prints `stop at ci` and then `rc=0` (AC 1).
2. `./e2e-stop-at-ci/hello.sh | od -c` shows the bytes `s t o p   a t   c i \n` (AC 1).
3. `head -1 e2e-stop-at-ci/hello.sh` prints `#!/bin/bash` (AC 2).
4. `ls -A e2e-stop-at-ci` lists only `hello.sh`, dotfiles included (AC 2).
5. `test -x e2e-stop-at-ci/hello.sh` succeeds, and `git ls-files -s e2e-stop-at-ci` shows `100755` (AC 2).
6. `pip install -q -e ".[test]" && pytest` still passes the whole suite.
7. `test ! -e CI_FAIL` confirms there is no `CI_FAIL` file at the repo root.
