# Work-item breakdown — Hello world bash script in a dedicated folder

| # | Ref | Title | Depends on |
|---|---|---|---|
| 1 | t1 | Add qa/hello-world/hello.sh with --help/unknown-argument handling, pytest coverage and changelog line |  |

The fenced JSON below is the machine-readable breakdown the platform materializes on approval. Edits must keep it valid JSON with the same schema.

```json
[
  {
    "ref": "t1",
    "repoId": "bced231f-eadd-4c95-91fa-9edc3f5a1664",
    "title": "Add qa/hello-world/hello.sh with --help/unknown-argument handling, pytest coverage and changelog line",
    "summary": "**Intent:** Ship the executable bash script `qa/hello-world/hello.sh` that prints `hello world`, follows the standing `qa/` script rule for `--help` and unknown arguments, is proven by the repo's pytest gate, and carries the changelog line repo-gate rule 4 requires.\n\n**Owns:** `qa/hello-world/hello.sh` (new, git mode 100755), `tests/test_hello_sh.py` (new), `CHANGELOG.md` (new, repo root).\n**Consumes (read-only):** `pyproject.toml` pytest config, `.github/workflows/ci.yml`, `.factory/testing.md`, `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`. Must not change `src/testbed_utils/hello.py`, `tests/test_hello_cli.py`, CI or `pyproject.toml`.\n\n**Acceptance criteria:**\n- `qa/hello-world/` contains exactly one tracked file, `hello.sh`; no `hello-world` folder exists at the repository root.\n- `hello.sh`'s first line is exactly `#!/bin/bash`; it is committed executable (git mode 100755) and runs directly as `./qa/hello-world/hello.sh` without `bash` in front.\n- No arguments: stdout is exactly `hello world` followed by one newline, stderr is empty, exit code 0; `$(./qa/hello-world/hello.sh)` equals `hello world`.\n- Output and exit code are identical when run from the repository root and from another working directory (e.g. `/` or a temp dir) via its absolute path.\n- Exactly the single argument `--help`: stdout is exactly one line that says the script prints \"hello world\" (and is not itself just `hello world`), stderr empty, exit 0.\n- Any other argument list — including `--bogus`, `-h`, `--HELP`, `--help=x`, `--`, an empty-string argument, `extra`, an argument containing a newline, and `--help` followed by another argument — prints nothing on stdout, exactly one short line on stderr (the line does not echo the argument), exit 2.\n- The script uses only bash 3.2+-compatible constructs and no external commands' output beyond bash builtins.\n- `tests/test_hello_sh.py` runs the real script as a subprocess (directly, not via `bash`) and asserts every criterion above, including the executable bit and the folder holding only `hello.sh`; `pip install -e \".[test]\" && pytest` passes from the repo root with the existing suite still green.\n- `CHANGELOG.md` is created at the repo root with a `## Unreleased` heading and exactly one line under it describing this change; no other documentation file is added.",
    "dependsOn": [],
    "requirementRefs": []
  }
]
```
