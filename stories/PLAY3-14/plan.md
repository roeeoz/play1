# Plan — PLAY3-14: `play1 --version` prints the CLI's version

## Context

PLAY3-14 adds a new console command `play1` to the `testbed-utils` package in `roeeoz/play1`. Its only capability is `--version`, which prints `play1 <version>` and exits 0. Run with no arguments, it prints `usage: play1 [--version]` and exits 0. Any other argument is refused: one line on stderr, empty stdout, exit 2. The version is written only in `pyproject.toml`. `testbed_utils.__version__` stays and is derived from that same source. A pytest test covers the flag. The change lands on the work branch `halo/feat/play3-14-20261129-091559`, cut from `main`. `spec.md` (the requirement, AC1–AC5 in §5), `hld.md` (the design and the CLI contract table in §5) and `work-items.md` (one work item, `t1`) sit beside this file in `stories/PLAY3-14/`.

## Research findings

**Change surface (facts read in the checkout at `1c89865`):**
- `pyproject.toml:7`: `version = "0.1.0"` is the version source to keep. `pyproject.toml:14-18` `[project.scripts]` has exactly `pdf-extract`, `testbed-num-summary`, `testbed-hello` and `guestbook`. There is no `play1` entry. The distribution name is `testbed-utils` (`pyproject.toml:6`). `requires-python = ">=3.10"` (`pyproject.toml:10`).
- `src/testbed_utils/__init__.py:28`: `__version__ = "0.1.0"` is the duplicate literal to replace. It is the only `0.1.0` and the only `__version__` anywhere under `src/` or `tests/` (grep). No test reads `__version__` today.
- `src/testbed_utils/__init__.py:8-12` imports the submodules eagerly. A new `testbed_utils.play1_cli` that imports `testbed_utils` sees a fully initialised package, so there is no circular-import risk as long as `__init__.py` does not import the CLI module.
- `src/testbed_utils/hello.py:20-23` shows the existing console-script shape: a module-level `main()` that uses `argparse`. Under the `play1` contract, argparse's default unknown-argument output (`usage:` line plus `error:` line) and prefix abbreviation are both wrong (`hld.md` §6). `hello.py` is a pattern only and is not to be reused.

**Tests and gate:**
- `tests/test_hello_cli.py:12-22` provides the in-process pattern: `run_main(args)` patches `sys.argv`, redirects stdout and stderr, and catches `SystemExit` to read the exit code.
- `tests/test_hello_sh.py:1-28` and `tests/test_qa_s3_greeting.py` provide the subprocess pattern (`subprocess.run(..., capture_output=True, text=True)`, `REPO_ROOT = Path(__file__).resolve().parent.parent`).
- The canonical gate is `.factory/testing.md:3-4` (`test-gate: pytest`, `local-test-gate: pip install -q -e ".[test]" && pytest`). It mirrors the `test` job in `.github/workflows/ci.yml:12-24` (Python 3.12, `pip install -e ".[test]"`, then `pytest`).
- `.factory/testing.md` declares one layer, `package-api` (`pytest`, production-path, `runBy: canonical-gate`). There is no `conftest.py` and no `sys.path` manipulation, so tests import `testbed_utils` only through the installed distribution. Distribution metadata is therefore always present under the gate.
- The `gate` job (`ci.yml:26-38`) fails only if `CI_FAIL` exists at the root. This change must not create it.
- The layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`): Python under `src/`, tests under `tests/`, no file over 200 KB.
- No linter, formatter or type checker is configured (`.factory/testing.md:9-11`).
- The repository has no `.factory/memory/` and no `.factory/delivery-assets`.

**External data:** none. `importlib.metadata` is stdlib (Python ≥3.8).

**To create:** `src/testbed_utils/play1_cli.py` and `tests/test_play1_cli.py`. Everything else is an edit to an existing file.

**Remaining unknowns:** none that block the work. The not-installed fallback value `0+unknown` is fixed by `hld.md` §6.

## Locked decisions and assumptions

**Locked decisions:**
- `play1` is a new command whose only capability is `--version`. It does not change any of the four existing commands (`spec.md` §8 Q1, FR1, FR8).
- The output contract for each argv case is fixed by `hld.md` §5 and the `t1` criteria:
  - `--version` → `play1 0.1.0\n` on stdout, exit 0.
  - No arguments, `--help` or `-h` → `usage: play1 [--version]\n` on stdout, exit 0.
  - Anything else → empty stdout, exactly one stderr line `play1: error: unrecognized arguments: <args joined by single spaces>`, exit 2.
  - The name in the output is always lowercase `play1`.
- `pyproject.toml` is the only place the version is written. `testbed_utils.__version__` stays a `str` and is derived from it (`spec.md` §8 Q2, FR5, FR6, AC2, AC5).
- The version is read with `importlib.metadata.version("testbed-utils")`. Parsing `pyproject.toml` with `tomllib` and `dynamic = ["version"]` were both rejected (`hld.md` §6).
- If the distribution metadata is missing (`PackageNotFoundError`), `__version__` is `"0+unknown"` and `import testbed_utils` does not fail (`hld.md` §6, `t1`).
- The CLI reads `testbed_utils.__version__`, so the CLI output and the attribute come from one code path (`hld.md` §6).
- Tests run in-process plus one subprocess run of the installed `play1` script, in `tests/test_play1_cli.py` (`hld.md` §2 and §6, `t1`).
- No CI change and no new dependency (`hld.md` §7, `t1`).

**Assumptions:**
- *Module name `play1_cli.py`.* Evidence: `hld.md` §2 names it and leaves the choice to the implementer. If wrong: only the entry-point string and the test import change.
- *A plain argv check replaces argparse.* Evidence: `hld.md` §6 allows either one. A plain check removes both argparse pitfalls (the two-line error and `allow_abbrev`) without overrides. If wrong: no behavioural difference, because the tests pin the contract either way.
- *Exit codes.* On success `main()` returns `None`. On refusal it raises `SystemExit(2)`. Evidence: setuptools' console-script wrapper calls `sys.exit(main())`, and `run_main` in the `test_hello_cli.py` pattern treats a missing `SystemExit` as 0. If wrong (for example `main()` returns `2` instead of raising), the in-process test would report exit 0 for refused arguments. The subprocess check and the in-process assertion on the refusal path both catch this.
- *Locating the installed script in the subprocess test.* Use `shutil.which("play1")`, falling back to `Path(sys.executable).parent / "play1"`. Evidence: the CI step `pip install -e ".[test]"` into the setup-python interpreter installs console scripts beside `sys.executable`, and that directory is on `PATH`. If wrong (for example a `--user` install), the test fails with a clear "play1 not found" message. It must not skip.
- *Arguments containing a newline* would make the error span several lines. Such an argv is not produced from a normal shell invocation, and the spec does not name it. It is left as is and is not tested.

## Solution proposal

**Version source.** In `src/testbed_utils/__init__.py`, replace the literal at line 28 with a lookup of `importlib.metadata.version("testbed-utils")`. Wrap the lookup in `try` / `except PackageNotFoundError` and fall back to `"0+unknown"`. Keep `__version__` as a plain module attribute at the end of the module, where it is now. `__all__` stays unchanged, because `__version__` was never in it. setuptools writes the metadata `Version` from `pyproject.toml:7`, so the version is still written once, and `0.1.0` disappears from `src/`.

**Command.** Add the new module `src/testbed_utils/play1_cli.py` with a single `main()` that reads `sys.argv[1:]`:
- `[]`, `["-h"]` or `["--help"]` → print the usage line to stdout.
- Exactly `["--version"]` → print `f"play1 {testbed_utils.__version__}"` to stdout.
- Any other argv:
  - write `play1: error: unrecognized arguments: ` followed by `" ".join(args)` and a newline to stderr;
  - raise `SystemExit(2)`.

The usage string and the program name are module constants so the tests can reference them. Matching is exact, which rules out abbreviations, `--version=x` and extra arguments by construction. Register the command with `play1 = "testbed_utils.play1_cli:main"` as a fifth `[project.scripts]` line. The existing four lines are not touched.

**Why this shape.** It is the smallest change that meets AC1–AC5. It adds no dependency, touches one line of the existing package code and one line of the manifest, and leaves the other commands untouched.

**Alternatives rejected:**
- argparse with overrides: more code to defeat its defaults.
- `tomllib`: not available on 3.10, and `pyproject.toml` is not shipped in a wheel.
- setuptools `attr:` dynamic version: moves the source of truth into `src/`, which contradicts FR5.
- Adding `--version` to the existing commands: a spec non-goal.

## Ordered implementation steps

1. **Derive `__version__` from metadata.** In `src/testbed_utils/__init__.py:28`, replace `__version__ = "0.1.0"` with the `importlib.metadata` lookup and the `PackageNotFoundError` → `"0+unknown"` fallback. Advances AC2 and AC5 (FR5, FR6). Covered by the `package-api` pytest layer (step 4: the metadata-equality, subprocess-fallback and no-literal tests).
2. **Add the CLI module.** Create `src/testbed_utils/play1_cli.py` with `main()` implementing the contract above. It imports `testbed_utils` for `__version__`, and `testbed_utils/__init__.py` must not import `play1_cli`. Validation and error path: every argv outside the three accepted forms is refused with exactly one stderr line, empty stdout and exit 2. Advances AC1 and AC4 (FR2–FR4). Covered by the `package-api` pytest layer (step 4, in-process tests).
3. **Register the console script.** In `pyproject.toml`, add `play1 = "testbed_utils.play1_cli:main"` to `[project.scripts]` after `guestbook`. Change nothing else in the file, the version line included. Advances FR1 and AC1. Covered by the `package-api` pytest layer (step 4, subprocess test of the installed script). Dependencies come from the gate's own `pip install -e ".[test]"`. Nothing new is acquired.
4. **Add the tests.** Create `tests/test_play1_cli.py`, using the `run_main` helper modelled on `tests/test_hello_cli.py:12-22` with `sys.argv[0]` set to `play1`. Advances AC3, plus AC1, AC2, AC4 and AC5 as proof. Layer: `package-api` (`pytest`). Cover:
   - `--version` → stdout equals `f"play1 {importlib.metadata.version('testbed-utils')}\n"`, stderr empty, exit 0.
   - Invoked under a different `argv[0]` (for example `/usr/bin/other`), output still starts with `play1 `.
   - No arguments, `--help` and `-h` → stdout `usage: play1 [--version]\n`, stderr empty, exit 0.
   - Parametrized refusals: `--foo`, `extra`, `-V`, `--vers`, `--version=x`, `--version extra`, `""` → stdout empty, stderr exactly `play1: error: unrecognized arguments: <joined>\n` (one line), exit 2.
   - `testbed_utils.__version__` is a `str` equal to `importlib.metadata.version("testbed-utils")` and to the version the CLI prints.
   - Fallback: a subprocess `[sys.executable, "-c", ...]` patches `importlib.metadata.version` to raise `PackageNotFoundError`, imports `testbed_utils` and prints `__version__`. Assert `0+unknown` and exit 0. Running it in a fresh interpreter avoids reloading the module inside the test process.
   - No duplicate literal: no file under `REPO_ROOT / "src"` contains `0.1.0`, and `pyproject.toml` contains `version = "0.1.0"`. Locate the repository root with the `REPO_ROOT` pattern from `tests/test_hello_sh.py:5`.
   - Installed script: run the resolved `play1` with `--version` in a subprocess. Assert stdout `play1 0.1.0\n`, empty stderr and exit 0. This literal is allowed in tests, and the `t1` criteria require it.

Steps 1–4 are one work item and must build and pass together. Implement them in this order.

## Work-item mapping

| Step | Work item | AC advanced |
|---|---|---|
| 1 — derive `__version__` from metadata | `t1` — Add the play1 command with --version, version derived from pyproject.toml | AC2, AC5 |
| 2 — `play1_cli.py` `main()` | `t1` | AC1, AC4 |
| 3 — `[project.scripts]` entry | `t1` | AC1 (FR1) |
| 4 — `tests/test_play1_cli.py` | `t1` | AC3 (proves AC1, AC2, AC4, AC5) |

`t1` is the only work item, and every step maps to it.

## Verification and CI gate

- **Canonical gate, in order** (provider CI, the `test` job at the exact head on Python 3.12): `pip install -e ".[test]"`, then `pytest`. The `gate` job must stay green, so no `CI_FAIL` file.
- **The one local run** is the gate's own: `run-tests-gate.sh --run` on the committed SHA. It runs `local-test-gate: pip install -q -e ".[test]" && pytest` from `.factory/testing.md:4`. Nothing else is run by hand, and there is no second worktree. The editable reinstall is required: without it, the `play1` script and the new metadata-backed `__version__` are not present.
- **Required layer:** `package-api` (`pytest`, production-path). It runs unprivileged in a pod. No other layer exists or is needed.
- **Provider CI configuration:** none. `.github/workflows/ci.yml` already runs the gate on `pull_request`.
- **`.factory/testing.md`:** no change. The new tests belong to the existing `package-api` layer.
- **`.factory/delivery-assets`:** not applicable, because no binary or generated deliverable is added.
- **Done means:**
  - `pytest` is green, with every existing test passing unchanged and all new `tests/test_play1_cli.py` cases passing, the installed-script subprocess test included (not skipped).
  - The layout gate holds: new Python in `src/testbed_utils/`, the new test in `tests/`, all files small.

## Risks and scope guards

**Risks:**
- *Stale editable metadata.* A future version bump needs a reinstall before it shows. CI reinstalls on every run, and version bumps are out of scope (`hld.md` §7).
- *Circular import.* Mitigated by keeping the import one-way: `play1_cli` → `testbed_utils`.
- *Script not found in the subprocess test.* Mitigated by `shutil.which` with the `sys.executable` fallback, and by a clear failure message rather than a skip.

**Scope guards (the implement phase must NOT):**
- change `version = "0.1.0"`, any other `[project]` field, the other four `[project.scripts]` entries, `[tool.*]` or the dependencies in `pyproject.toml`;
- touch `src/testbed_utils/hello.py`, `numsummary.py`, `pdfutils.py`, `src/guestbook/`, `__all__` or the other imports in `src/testbed_utils/__init__.py`;
- add `--version` to existing commands, add `-V`, or add any `play1` capability beyond the contract;
- add a `conftest.py`, `sys.path` manipulation, a new dependency, a linter or any CI or `.factory/` change;
- edit `spec.md`, `hld.md` or `work-items.md`;
- create `CI_FAIL`;
- skip, xfail, delete or weaken any existing or new test to reach green. A check that cannot pass is reported blocked.

## Clarification outcomes

None. The spec's two blocking questions (what "the play1 CLI" is, and where the version comes from) were already settled by the developer at intake (`spec.md` §8), and the plan raises none.
