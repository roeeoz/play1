# FINL-1 — Hello world bash script in a dedicated folder

## Context
The epic's only story: add a minimal runnable bash script, `hello-world/hello.sh`, that prints
`hello world`, in a new folder that holds nothing else. Repo: `play1`, work branch
`halo/feat/finl-1-20261129-180244`, target branch `bench/two-lines/smoke`. No `hello-world/`
folder exists today; there is no existing shell script to reuse.

Repo facts (checked in the checkout):
- `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md` (the merge-request gate):
  - Rule 2: a new shell script must be executable and start with a shebang. The script below does both.
  - Rule 4: a PR whose diff does not add a line under `## Unreleased` in `CHANGELOG.md` gets
    blocker `PLAY-G4`. `CHANGELOG.md` does not exist at the repo root.
- `.factory/testing.md`: the only gate is `pip install -e ".[test]" && pytest` (CI `test` job).
  No linter or formatter is configured.

## Changes
1. **`hello-world/hello.sh`** (new, mode `100755`), exactly:
   ```bash
   #!/bin/bash
   printf 'hello world'
   ```
   The output is exactly the 11 bytes `hello world`: no newline, nothing on stderr, exit code 0.
   This is the literal reading of AC1 ("prints exactly") and AC4 ("no leading or trailing
   whitespace and no additional lines"). Commit the executable bit through git: run `chmod +x`, then
   confirm `git ls-files -s hello-world/hello.sh` shows `100755` (`core.fileMode` is `true` in this checkout).
2. **`tests/test_hello_world_script.py`** (new): a small pytest module so the repo's gate (CI
   `pytest`) checks the acceptance criteria. It finds the repo root from `__file__`, then checks:
   - AC1/AC3: `subprocess.run([script_path], capture_output=True)` with no `bash` prefix gives
     returncode 0 and empty stderr.
   - AC1/AC4: raw `stdout == b"hello world"`, byte for byte, with no stripping and no splitting.
   - AC3: the first line of the file is exactly `#!/bin/bash`, and `os.access(path, os.X_OK)` is true.
   - AC2: `os.listdir(<repo>/hello-world) == ["hello.sh"]`.
   It uses only the standard library, so no new dependencies.

Nothing else changes: no CI edits, no README or other docs, no `CHANGELOG.md`, no other scripts.

## Open conflict for the developer: story scope vs. the repo gate
The story puts documentation files out of scope. The repo gate's rule 4 blocks any PR that doesn't
add a `CHANGELOG.md` line. The plan follows the story, so the gate will report `PLAY-G4` on this PR.
If the developer wants the gate satisfied, they can widen the scope by adding a root `CHANGELOG.md`
with `## Unreleased` and one line:
`- FINL-1: add hello-world/hello.sh, a hello-world bash script in its own folder.`
The file would sit at the root, so `hello-world/` would still hold only `hello.sh`. The build adds it
only if the developer says so when approving.

## Verification
From the repo root:
```bash
./hello-world/hello.sh; echo " exit=$?"         # → hello world exit=0
./hello-world/hello.sh | od -c                  # → h e l l o   w o r l d   (11 bytes, no \n)
ls -A hello-world                               # → hello.sh
head -1 hello-world/hello.sh                    # → #!/bin/bash
git ls-files -s hello-world/hello.sh            # → 100755 ...
pip install -e ".[test]" && pytest              # full suite green, incl. new test
```
Before finishing, also run the security checklist (`harel-dev:security-checklist`). The change has
no secrets, network access or dependencies, so nothing is expected to come up.
