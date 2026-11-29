## Context

FINS-1 adds one executable bash script, `qa/hello-world/hello.sh`. Run with no arguments, it prints exactly `hello world` and exits 0. `--help` prints one summary line and exits 0. Any other argument prints a one-line error on stderr and exits 2, as the standing `qa/` script rule requires. The criteria (spec §5, AC1–AC7) cover the output, folder isolation, direct execution through the `#!/bin/bash` shebang, exact output, `--help`, unknown arguments, and one `CHANGELOG.md` line under `## Unreleased`. The change lands in `play1` on the work branch `halo/feat/fins-1-20261129-180916`, which was cut from `bench/two-lines/smoke`. `spec.md`, `hld.md` and `work-items.md` sit beside this file in `stories/FINS-1/`. The HLD's CLI contract table (hld.md §5) is the behaviour reference.

## Research findings

- **Absent on base (fact):** there is no `qa/` directory, no `hello-world/` and no `CHANGELOG.md` at the repository root. All three paths are new.
- **Layout:** the Python `src/` layout comes from `pyproject.toml` (`[tool.setuptools.packages.find] where = ["src"]`). pytest is configured with `testpaths = ["tests"]` and `addopts = "-q"` in `pyproject.toml`. There is no `conftest.py`. The script is not Python and is not packaged, so `pyproject.toml` needs no change.
- **Test conventions:** tests locate files relative to themselves, for example `FIXTURES = pathlib.Path(__file__).parent / "fixtures"` at `tests/test_num_summary_cli.py:11` and `tests/test_pdfutils.py:7`. CLI tests assert the stdout, stderr and exit-code triple and parametrize bad arguments (`tests/test_hello_cli.py`, `TestBadOption`). The new test follows the same shape but runs the script through `subprocess` rather than calling `main()`.
- **Unrelated namesake:** `src/testbed_utils/hello.py` and `tests/test_hello_cli.py` implement a Python `Hello, world!` command (`testbed-hello`). They are out of scope and stay untouched.
- **Canonical gate:** `.factory/testing.md` declares one required layer, `package-api` (`pytest`, `runBy: canonical-gate`). The CI `test` job in `.github/workflows/ci.yml` runs `pip install -e ".[test]"` then `pytest` on `ubuntu-latest` with Python 3.12. The `gate` job fails only if `CI_FAIL` exists at the root. There is no linter, formatter or type checker.
- **Repository gate (merge-request slot):** `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md` rule 1 puts tests under `tests/`. Rule 2 requires a new shell script to be executable and start with a shebang. Rule 3 caps each file at 200 KB. Rule 4 requires a line under `## Unreleased` in `CHANGELOG.md`; without it the gate raises blocker `PLAY-G4`.
- **Executable bit:** no file in the repository is tracked as mode `100755` today. The script is the first, so the mode must reach the index explicitly.
- **External data:** none. No unknowns remain.

## Locked decisions and assumptions

**Locked decisions**
- Path `qa/hello-world/hello.sh`, alone in its folder, with no root-level `hello-world/` (spec FR1, AC1–AC2; standing `qa/` rule).
- First line exactly `#!/bin/bash`, git mode `100755`, runs without a `bash` prefix (spec FR2, AC3; repo-gate rule 2).
- With no arguments, stdout is `hello world\n`, stderr is empty and the exit code is 0 (spec FR3, AC1, AC4). The one trailing newline is allowed (spec §9).
- `--help` is accepted only as the exact single token: one stdout line saying the script prints "hello world", never just `hello world`, exit 0. `-h`, `--HELP`, `--help=x` and `--help` followed by another argument are refused (hld.md §5–§6, AC5).
- Every other argument list gets one short stderr line that never echoes the argument, empty stdout, exit 2 (hld.md §5–§6, AC6).
- Only bash 3.2+ constructs and builtins (hld.md §7; work-item t1).
- Verification is a pytest subprocess test in `tests/test_hello_sh.py`, with no CI change (hld.md §2, §6).
- New `CHANGELOG.md` with `## Unreleased` and one line, and no other documentation (spec FR6, AC7; repo-gate rule 4).

**Assumptions**
- The folder-purity check lists the filesystem entries of `qa/hello-world/` and does not shell out to `git ls-files`. Evidence: CI uses a fresh checkout, and nothing generates files in that folder (no `__pycache__`, because it holds no Python). If this is wrong, a stray local file fails the test locally, which is the intended signal and has no CI impact.
- The `--help` wording is the implementer's choice within the contract, for example `Usage: hello.sh — prints "hello world" to standard output.` (spec §8). If the owner wants different wording, only one line of text and its test change.
- The error wording is the implementer's choice, for example `hello.sh: unknown argument (try --help)`.

## Solution proposal

Add a self-contained bash script beside the Python package. It does not touch the package, CI or `pyproject.toml`, so the existing `pytest` gate is the only way it is verified.

- **Script shape:** use the shebang, then one branch on the arguments.
  - When the argument count is 0, `printf 'hello world\n'` and exit 0.
  - When the count is 1 and `$1` is exactly `--help`, `printf` the summary line and exit 0.
  - Otherwise, `printf` the fixed error line to stderr (`>&2`) and exit 2.
  - Use `printf` with a literal format, not `echo`, so no argument or locale can change the output.
  - Use `[ "$#" -eq 0 ]` and `[ "$#" -eq 1 ] && [ "$1" = "--help" ]` tests, which work in bash 3.2.
  - Do not use `set -u` traps, `getopts`, path resolution or external commands. The output is independent of the working directory because the script resolves nothing.
- **Test shape:** `tests/test_hello_sh.py` resolves `SCRIPT = pathlib.Path(__file__).resolve().parent.parent / "qa" / "hello-world" / "hello.sh"`.
  - Run it with `subprocess.run([str(SCRIPT), *args], capture_output=True, text=True)` and no `bash` prefix, so a missing executable bit or a bad shebang fails the test.
  - Run it with `cwd` set to the repository root and to `tmp_path`.
  - The test classes mirror `tests/test_hello_cli.py`: greeting, help, bad arguments (parametrized), and file properties (first line, `os.access(..., os.X_OK)`, folder contents, no root `hello-world/`).
  - The newline-containing argument is passed as a list element, so no shell quoting is involved.
- **Executable mode:** run `chmod +x` before `git add`, then confirm the index entry reads `100755` (`git ls-files -s qa/hello-world/hello.sh`). On a filesystem with `core.fileMode=false`, use `git update-index --chmod=+x`.
- **Alternatives rejected:**
  - A bats or shunit2 shell test framework would add tooling and a new layer that `.factory/testing.md` does not declare.
  - Putting the test inside `qa/hello-world/` would break FR1 and repo-gate rule 1.
  - Echoing a sanitized argument in the error line adds complexity, and an argument containing a newline could make the error span two lines.
  - Accepting `-h` contradicts the standing rule, which names only `--help`.

## Ordered implementation steps

1. **Create `qa/hello-world/hello.sh` (new).** Write the shebang and argument branch described above, using only builtins. Set the executable bit and confirm index mode `100755`. Advances AC1, AC3, AC4, AC5 and AC6. Layer: `package-api` (pytest), covered in step 2.
2. **Create `tests/test_hello_sh.py` (new)** with these tests:
   - Greeting: stdout is `"hello world\n"`, stderr is `""`, the exit code is 0, and `stdout.rstrip("\n") == "hello world"` stands in for `$(...)` capture. Run from the repository root and from `tmp_path` (AC1, AC4, spec edge cases).
   - Help: stdout has exactly one `\n` and is non-empty, mentions `hello world`, and is not equal to `"hello world\n"`. Stderr is empty and the exit code is 0 (AC5).
   - Bad arguments, parametrized over `["--bogus"]`, `["-h"]`, `["--HELP"]`, `["--help=x"]`, `["--"]`, `[""]`, `["extra"]`, `["a\nb"]` and `["--help", "x"]`. Stdout is `""`. Stderr is non-empty, ends with one `\n`, has no other newline, and does not contain the argument when the argument is non-empty. The exit code is 2 (AC6).
   - File properties: the first line is exactly `#!/bin/bash` and `os.access(SCRIPT, os.X_OK)` holds (AC3). `sorted(os.listdir(SCRIPT.parent)) == ["hello.sh"]` (AC2). The repository root has no `hello-world` entry (FR1).

   Layer: `package-api` (pytest). The validation and error paths are the bad-argument cases. Authorization, tenancy and concurrency do not apply: the script is stateless, keeps no state and takes no input beyond its arguments.
3. **Create `CHANGELOG.md` (new, repository root)** with the heading `## Unreleased` and one bullet, for example `- Add qa/hello-world/hello.sh, a hello-world bash script (FINS-1).` Add no other documentation file. Advances AC7. Layer: none in pytest. The repo-gate rule 4 check (`PLAY-G4`) on the merge request covers it.

Dependencies come from the existing install: `pip install -e ".[test]"` pulls `pytest>=8`. The test uses only the standard library (`subprocess`, `os`, `pathlib`). There are no generated deliverables and no binaries, so nothing goes in `.factory/delivery-assets`.

## Work-item mapping

| Step | Work item |
|---|---|
| 1 — `qa/hello-world/hello.sh` | t1 — Add qa/hello-world/hello.sh with --help/unknown-argument handling, pytest coverage and changelog line |
| 2 — `tests/test_hello_sh.py` | t1 — same |
| 3 — `CHANGELOG.md` | t1 — same |

`t1` is the only work item, and every step belongs to it.

## Verification and CI gate

- **Canonical gate (order):** `pip install -e ".[test]"`, then `pytest` from the repository root. This is the `test` job in `.github/workflows/ci.yml`, run by provider CI at the exact head and credited as layer `package-api`. The `gate` job must stay green; add no `CI_FAIL` file.
- **The one local run:** the gate's own `run-tests-gate.sh --run` on the committed SHA. Do not run `pytest` by hand beside it and do not use a second worktree.
- **Pod suitability:** the `package-api` layer runs unprivileged in a pod. It needs `/bin/bash`, which exists on `ubuntu-latest` and in a standard Linux pod.
- **CI configuration:** no change. `pytest` collects `tests/test_hello_sh.py` through the existing `testpaths`.
- **`.factory/testing.md` and `.factory/delivery-assets`:** no new layer and no new asset, so neither changes.
- **Done means:**
  - The provider `test` job is green at head, with the new module's tests passing and the existing suite unchanged and green.
  - The `gate` job is green.
  - The repo-gate verdict passes, with no `PLAY-G2` (executable and shebang) and no `PLAY-G4` (changelog).
  - The diff touches exactly `qa/hello-world/hello.sh` (mode `100755`), `tests/test_hello_sh.py` and `CHANGELOG.md`.

## Risks and scope guards

**Risks**
- **Executable bit lost** (mode `100644`): direct execution fails with `PermissionError` and repo-gate rule 2 breaks. Mitigation: verify the index mode in step 1, and the subprocess tests in step 2 run the script without `bash`.
- **CRLF line endings or a BOM:** the shebang breaks (`/bin/bash^M`). Mitigation: write the file with LF and no BOM. The first-line assertion uses an exact match.
- **bash 3.2 versus 5.x behaviour:** avoid `[[ … ]]` extensions beyond 3.2, `${var,,}` and `mapfile`. The planned constructs are POSIX `[` tests and `printf`.
- **Folder purity:** any extra file in `qa/hello-world/` fails AC2. Put nothing else there.

**Scope guards (the implement phase must NOT)**
- Change `src/testbed_utils/hello.py`, `tests/test_hello_cli.py`, `pyproject.toml`, `.github/workflows/ci.yml`, `.factory/testing.md` or `README.md`.
- Add a README or any other documentation file, a second script, a shell test framework or a CI job.
- Put a test or any other file inside `qa/hello-world/`, or create a root-level `hello-world/`.
- Accept `-h` or any `--help` variant, or echo user arguments in the error line.
- Make a failing check pass by deleting, skipping, `xfail`-ing or weakening a test. Report a check that cannot pass as blocked.

## Clarification outcomes

None.
