# Plan — AW-DESC-7731: `qa/aw.sh` prints "aw" and exits 0

Story: *QA-20261218-AW t10 description in chat* (built-in tracker, plan folder `stories/f4c0f2e1/`).

## Context
The story asks for one new script, `qa/aw.sh`, that prints `aw` and exits 0. The repo already has several
one-line qa scripts like it. Four of them have no test that names them: `qa/qa-20261130-s3-c.sh`, `qa/qa-20261130-s3-hello.sh`,
`qa/qa-20261130-s4-hello.sh` and `qa/s2-hello.sh`. Nothing in the repo, in `.factory/` or in CI requires a test per script. The repo's MR layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`)
requires two things of a new shell script: rule 2 says it must be executable and must start with a shebang.

## Change (repo `roeeoz/play1`, branch `halo/feat/f4c0f2e1-20261218-225918`)

**New `qa/aw.sh`**, committed as executable (git mode `100755`; use `git update-index --chmod=+x` if needed). It follows the pattern of
`qa/qa-20261130-s3-c.sh`:
```sh
#!/bin/sh
# Prints "aw"; the QA-20261218-AW script (AW-DESC-7731).
printf 'aw\n'
```
The exit status is 0 because `printf` is the last command and succeeds. The output is exactly `aw` followed by a trailing newline
(`aw\n`). The developer asked for this in chat, and every sibling script does the same (`printf '...\n'`).

That is the whole code change. It adds no test, because the story asks for none and the repo does not require one per qa script.
The platform's process has the build keep its log in `stories/f4c0f2e1/implementation-log.md`. That file is in the plan folder and is not part of the code change.

## Verification (no install needed)
- `qa/aw.sh; echo $?` prints `aw` and then `0`.
- `sh qa/aw.sh | od -c` shows exactly `a w \n`.
- `git ls-files -s qa/aw.sh` shows mode `100755`. Together with the `#!/bin/sh` first line, this meets gate rule 2.
- CI is unaffected. `.github/workflows/ci.yml` has two jobs. `test` runs `pytest`, with `testpaths = ["tests"]` in `pyproject.toml`.
  `gate` fails only if a `CI_FAIL` file exists at the repo root. No job lints or collects anything under `qa/`.
