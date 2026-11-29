# HLD — PLAY3-14: `play1 --version` prints the CLI's version

## 1. System Overview

- **What:** a new console command `play1`, installed by the `testbed-utils` package beside the four existing scripts, whose only capability is `--version` (prints `play1 <version>`, exit 0). With no arguments it prints `usage: play1 [--version]`, exit 0; any other argument is refused (one stderr line, empty stdout, exit 2).
- **Problem:** developers cannot tell which build of play1 they are running.
- **Single version source:** the version is written only in `pyproject.toml` (`version = "0.1.0"`, line 7). Today it is duplicated at `src/testbed_utils/__init__.py:28` (`__version__ = "0.1.0"`); that literal is replaced by a value derived from the installed distribution's metadata, which setuptools builds from `pyproject.toml`.
- **Verified against the code (branch `main` / work branch at `dbd4426`):** `pyproject.toml` `[project.scripts]` has exactly `pdf-extract`, `testbed-num-summary`, `testbed-hello`, `guestbook`; no `play1` script and no `--version` anywhere. This matches the spec.

## 2. Architecture Overview

- **`pyproject.toml`** — the one place the version is written; gains one `[project.scripts]` entry `play1 = "testbed_utils.<new module>:main"`. Existing entries untouched.
- **`src/testbed_utils/__init__.py`** — `__version__` stays public, now derived at import time from `importlib.metadata.version("testbed-utils")` (stdlib, Python ≥3.8; repo requires ≥3.10, CI runs 3.12).
- **New module `src/testbed_utils/play1_cli.py`** (name is the implementer's call; must live under `src/testbed_utils/`) — the `play1` entry point; reads the version from `testbed_utils.__version__` so the CLI output and the attribute can never disagree.
- **New test `tests/test_play1_cli.py`** — pytest coverage, following the in-process `main()` + `patch("sys.argv")` pattern of `tests/test_hello_cli.py`.
- No external dependencies added. Existing modules (`hello.py`, `numsummary.py`, `pdfutils.py`, `guestbook/app.py`) are not touched.

## 3. Data Flow Design

Synchronous, in-process, no state:

1. `pip install -e .` (or a wheel install) → setuptools writes the distribution metadata with `Version: 0.1.0` from `pyproject.toml` and installs the `play1` console script.
2. `import testbed_utils` → `__version__ = importlib.metadata.version("testbed-utils")` → `"0.1.0"`.
3. `play1 --version` → entry point reads `testbed_utils.__version__` → writes `play1 0.1.0\n` to stdout → exit 0.

Running from a bare checkout without installing: the repo's gate (`.factory/testing.md`) states the suite has no `conftest.py`/`sys.path` hacks and imports only through the installed distribution, so tests always see metadata. See §6 for the not-installed fallback.

## 4. Component Breakdown

| Component | Responsibility | In / Out | Repo |
|---|---|---|---|
| `pyproject.toml` | single version source; registers `play1` script | — / metadata + console script | roeeoz/play1 |
| `src/testbed_utils/__init__.py` | expose `__version__` derived from metadata | distribution metadata / `str` | roeeoz/play1 |
| `src/testbed_utils/play1_cli.py` (new) | parse argv, print version / usage / error, set exit code | argv / stdout, stderr, exit code | roeeoz/play1 |
| `tests/test_play1_cli.py` (new) | cover FR2–FR7 | — | roeeoz/play1 |

## 5. Interface Contracts

CLI contract of `play1` (argv after the program name; the name in output is always lowercase `play1`, whatever `sys.argv[0]` is):

| argv | stdout | stderr | exit |
|---|---|---|---|
| `--version` | `play1 0.1.0\n` (exactly; no `v` prefix) | empty | 0 |
| *(none)* | `usage: play1 [--version]\n` | empty | 0 |
| `--help` or `-h` | `usage: play1 [--version]\n` (spec §9 assumption: if supported, same line) | empty | 0 |
| anything else — `--foo`, `extra`, `-V`, abbreviations such as `--vers`, `--version=x`, `--version` plus any further argument, an empty-string argument | empty | exactly one line: `play1: error: unrecognized arguments: <the arguments joined by single spaces>` | 2 |

Python contract: `testbed_utils.__version__` remains a `str` equal to `importlib.metadata.version("testbed-utils")` (today `"0.1.0"`).

## 6. Key Technical Decisions

- **Version via `importlib.metadata`, not by parsing `pyproject.toml`.** `tomllib` is 3.11+ while the package declares `requires-python >=3.10`, and `pyproject.toml` is not shipped inside an installed wheel; distribution metadata is available in every install mode (editable included) and is generated from `pyproject.toml`, so the version stays written once. Alternative rejected: setuptools `dynamic = ["version"]` with `attr:` — that would move the source of truth out of `pyproject.toml`, contrary to the spec.
- **Not-installed fallback:** if the distribution is not found (`PackageNotFoundError`, e.g. `PYTHONPATH=src` without install), `import testbed_utils` must not crash — `__version__` falls back to the string `"0+unknown"` (a PEP 440 local version, no repeated literal). This path is never the shipped one; it only keeps the library importable.
- **Do not use argparse's defaults for the error path.** Checked by running Python: an argparse `--version` action prints to stdout and exits 0 (fine), but an unknown argument prints **two** lines to stderr (`usage: …` + `play1: error: …`), violating FR4's one line, and `allow_abbrev` makes `--vers` print the version, violating "any other argument → exit 2". The implementer may use argparse only if both are overridden; a plain argv check is equally acceptable.
- **CLI reads `testbed_utils.__version__`** so CLI output and the attribute share one code path.
- **Tests in-process** (like `tests/test_hello_cli.py`) for the contract table, plus one subprocess run of the installed `play1` console script to prove FR1 (it is on `PATH`/in the interpreter's scripts dir after the gate's `pip install -e ".[test]"`).

## 7. Risks & Constraints

- **Stale editable metadata:** with `pip install -e .`, the recorded version is fixed at install time; bumping `pyproject.toml` needs a reinstall before `play1 --version` shows it. Acceptable: CI reinstalls on every run, and version bumps are out of scope.
- **Gates:** CI `test` job (`.github/workflows/ci.yml`, Python 3.12, `pip install -e ".[test]"` then `pytest`) and the layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`: Python under `src/`, tests under `tests/`, no file > 200 KB). The design satisfies both; no CI change is needed. No linter/formatter is configured.
- **Existing behaviour:** the four existing scripts and `testbed_utils`'s other exports must not change (FR8); the full existing suite must stay green.
- **Scale/security:** none relevant — local, offline, stateless command; no input other than argv.
- The qa standing rule applies to `qa/` scripts, not to `play1`; FR4 nonetheless matches it.
