# FINL-1 — Hello world bash script in a dedicated folder: implementation log

## What was built
Commit `31211dd` on `halo/feat/finl-1-20261129-180244` (target `bench/two-lines/smoke`):

- **`hello-world/hello.sh`** (new, git mode `100755`):
  ```bash
  #!/bin/bash
  printf 'hello world'
  ```
  It prints exactly the 11 bytes `hello world`, with no trailing newline (AC1, AC4), and exits 0.
- **`tests/test_hello_world_script.py`** (new, standard library only). It runs the script directly with
  no `bash` prefix and checks exit code 0, empty stderr and stdout `== b"hello world"` (AC1, AC3, AC4).
  It also checks that the first line is `#!/bin/bash` and the file is executable (AC3), and that
  `hello-world/` holds only `hello.sh` (AC2).

The build followed the plan with no departures. No CI, docs or other scripts were changed.

## Verification (run locally, macOS, Python 3.14, fresh venv)
| Command | Result |
|---|---|
| `./hello-world/hello.sh; echo " exit=$?"` | `hello world exit=0` |
| `./hello-world/hello.sh \| od -c` | `h e l l o   w o r l d`, 11 bytes (`0000013`), no `\n` |
| `ls -A hello-world` | `hello.sh` |
| `head -1 hello-world/hello.sh` | `#!/bin/bash` |
| `git ls-files -s hello-world/hello.sh` | `100755 …` |
| `pip install -e ".[test]" && pytest` | 122 passed (the 4 new tests included) |

CI runs on Python 3.12 (Linux). That run at the head commit is the authoritative result, and it was not observed here.

## Open: repo gate rule 4 (`PLAY-G4`)
As the approved plan said, this PR adds no `CHANGELOG.md`, because the story puts documentation files
out of scope. The repo's merge-request gate
(`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`, rule 4) is therefore expected to report
`PLAY-G4`. If the reviewer wants the gate satisfied, add a root `CHANGELOG.md` with `## Unreleased` and
the line `- FINL-1: add hello-world/hello.sh, a hello-world bash script in its own folder.` The
`hello-world/` folder still holds only `hello.sh` either way.

## Notes
- The output has no trailing newline, so in an interactive shell the prompt appears right after
  `hello world`. This was the plan's deliberate choice, made for AC4.
- The AC2 test uses an exact `os.listdir` comparison. A stray local file in `hello-world/` (for example
  macOS `.DS_Store`) would make it fail locally. It does not affect CI.
