# Plan — QA-20261225-S3 P2A stop check

## Context
The story asks for a new module `src/testbed_utils/farewell.py` with two functions and one pytest file that covers both. Nothing else. The repo is a setuptools `src/` layout. Its gate is `pip install -e ".[test]" && pytest` (`.factory/testing.md`). Tests import through the installed package, with no conftest.

## Repo facts checked (at `023121e`)
- **Imports:** no `conftest.py` exists, and no test touches `sys.path`. `pyproject.toml` sets `[tool.setuptools.packages.find] where = ["src"]` and `testpaths = ["tests"]`. Existing tests import as `from testbed_utils.<module> import ...` (e.g. `tests/test_qa_20261225_s3_greeting.py`), and the new test does the same. No path setup is needed.
- **Gate:** `.factory/testing.md` names `pip install -q -e ".[test]" && pytest` as the local gate. `pyproject.toml` defines the extra: `[project.optional-dependencies] test = ["pytest>=8"]`.
- **No name clash:** `src/testbed_utils/__init__.py` imports only `dateutils`, `hello`, `numutils`, `pdfutils` and `textutils` names. Neither `s3_greeting.farewell` nor the new module is re-exported, so `testbed_utils.farewell` is unambiguously the new submodule.

## Change — `roeeoz/play1`
1. **Create `src/testbed_utils/farewell.py`**
   - `farewell(name: str) -> str` returns `f"Goodbye, {name}."`.
   - `wave(name: str) -> str` returns `f"BYE, {name.upper()}!"`.
   - Use `from __future__ import annotations`, a module docstring and short function docstrings, as `src/testbed_utils/s3_greeting.py` does.
2. **Create `tests/test_farewell.py`**
   - It imports from `testbed_utils.farewell` and asserts the following:
     - `farewell("Ada") == "Goodbye, Ada."`
     - `wave("Ada") == "BYE, ADA!"`
     - `wave("bob") == "BYE, BOB!"`: a lowercase input is upper-cased.

## Decisions
- **No default name, no stripping, no blank→"world" fallback.** The story doesn't ask for any of these, so the build adds none, even though `s3_greeting.farewell` has them.
- **`s3_greeting.py` stays as it is.** It already has a different `farewell` (`"goodbye, {name}"`). The new module is separate, and nothing in `__init__.py` re-exports either one.

## Left out
- No changes to `__init__.py`, the README, the CLI or `pyproject.toml`.

## Verification
- Run `pip install -q -e ".[test]" && pytest` from the repo root. The full suite must pass, including `tests/test_farewell.py`.
