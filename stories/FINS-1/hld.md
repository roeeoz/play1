# HLD — Hello world bash script in a dedicated folder (FINS-1)

## 1. System Overview

- **What:** one new executable bash script, `qa/hello-world/hello.sh`, that prints `hello world`, answers `--help` with one line, and refuses every other argument (exit 2) per the standing `qa/` script rule.
- **Why:** a verified, runnable shell starting point that is safe inside `$(...)` and does not clutter existing directories.
- **Grounding (base `bench/two-lines/smoke` @ `40bcff3`):** neither `qa/` nor `CHANGELOG.md` exists yet; the repo is a Python `src/` layout (`pyproject.toml` → `where = ["src"]`, pytest `testpaths = ["tests"]`). The existing `src/testbed_utils/hello.py` / `tests/test_hello_cli.py` (Python, `Hello, world!`) is unrelated and untouched.

## 2. Architecture Overview

- **Script** `qa/hello-world/hello.sh` — the only file in its folder, git mode `100755`, first line `#!/bin/bash`. No dependencies beyond bash builtins.
- **Test** `tests/test_hello_sh.py` — pytest module that runs the script as a subprocess. It lives in `tests/` (repo-gate rule 1: tests under `tests/`; FR1: the script folder holds nothing else) and is picked up by the existing `pytest` gate with no CI change.
- **Changelog** `CHANGELOG.md` (new, root) — `## Unreleased` heading plus one line for this change (repo-gate rule 4 / `PLAY-G4`).
- No change to `.github/workflows/ci.yml`, `pyproject.toml` or `src/`.

## 3. Data Flow Design

- Synchronous, stateless: argv → decision → one line on stdout (or stderr) → exit code. No files read or written, no environment consumed, no state.
- Output does not depend on the working directory (the script never resolves paths).

## 4. Component Breakdown

| Component | Responsibility | In / Out | Repo |
|---|---|---|---|
| `qa/hello-world/hello.sh` | Greeting + argument contract | argv → stdout/stderr + exit code | play1 |
| `tests/test_hello_sh.py` | Prove the contract through the real file via subprocess | — | play1 |
| `CHANGELOG.md` | Satisfy repo-gate rule 4 | — | play1 |

## 5. Interface Contracts

CLI contract (the only interface), settled for every case:

| Invocation | stdout | stderr | exit |
|---|---|---|---|
| no arguments | exactly `hello world\n` | empty | 0 |
| exactly one argument `--help` | exactly one line (one `\n`), saying the script prints "hello world"; not itself the greeting `hello world` | empty | 0 |
| any other argument list — e.g. `--bogus`, `-h`, `--HELP`, `--help=x`, `--`, `""` (empty string), `extra`, or `--help` plus any further argument | empty | exactly one line, short, does **not** echo the argument (so an argument containing a newline cannot make it multi-line) | 2 |

- `$(./qa/hello-world/hello.sh)` equals `hello world` from any working directory.

## 6. Key Technical Decisions

- **Verification via pytest subprocess**, not a shell test framework: the only declared test layer is `pytest` (`.factory/testing.md`), so the script is proven there without adding tooling or touching CI.
- **Strict argv matching:** only the exact single token `--help` is accepted; `-h` is refused because the standing rule names only `--help`.
- **Error line does not echo the argument:** guarantees the one-line stderr rule for any input (alternative — echoing a sanitized argument — adds complexity for no requirement).
- **One work item:** script, test and changelog line are a single small vertical slice; splitting would yield a tests-only or changelog-only PR, which is not independently shippable.

## 7. Risks & Constraints

- **Executable bit lost:** if committed as `100644`, direct execution fails and repo-gate rule 2 breaks. The test asserts the file is executable and runs it directly (no `bash` prefix), so a lost bit fails CI.
- **Platform:** CI runs `ubuntu-latest` where `/bin/bash` exists; macOS ships bash 3.2 at `/bin/bash` — the script must use only constructs valid in bash 3.2+.
- **Folder purity:** a stray file in `qa/hello-world/` (e.g. a README or test) breaks FR1; the test asserts the folder's tracked contents are exactly `hello.sh`.
- No scale, performance or security surface: no input is evaluated, no files, no network, no secrets.

## 8. Assumptions

- The trailing newline from `echo` is allowed (spec §9); captured output equals `hello world`.
- `--help` wording is chosen by the implementer within the contract above (spec leaves it to STRUCTURE).
- `CHANGELOG.md` does not exist on the base, so this PR creates it with a `## Unreleased` heading and one line.
