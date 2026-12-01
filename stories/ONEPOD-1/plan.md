# ONEPOD-1 — e2e-onepod: a one-pod greeting script

## Context
Story ONEPOD-1 asks for a standalone Python script, `scripts/onepod_hello.py`. When run as
`python scripts/onepod_hello.py`, it prints exactly `one pod` and exits 0. One pytest test
under `tests/` runs the script and checks what it prints. No other file may change.

What the repo has today (`roeeoz/play1`, branch `halo/feat/onepod-1-20261201-005527`, cut from `main`):
- There is no `scripts/` directory yet, so the build creates it.
- `pyproject.toml` already sets `testpaths = ["tests"]`, and CI (`.github/workflows/ci.yml`) runs
  `pip install -e ".[test]"` then `pytest` on Python 3.12. `.factory/testing.md` names `pytest`
  as the only gate. The repo has no linter or formatter.
- There is no `conftest.py`. Existing script tests such as `tests/test_qa_20261109_s1_a.py` use
  `subprocess.run(..., capture_output=True, text=True, timeout=10)` and find files through
  `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`. The new test follows the same pattern.

## Changes (exactly 2 new files, nothing else)

### 1. `scripts/onepod_hello.py` (new)
```python
"""Print the one-pod greeting."""


def main() -> int:
    print("one pod")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
- Uses only the standard library and imports nothing from the package. It is not added to
  `pyproject.toml` (the story says no other file changes).
- Add no `__init__.py` under `scripts/`.

### 2. `tests/test_onepod_hello.py` (new)
```python
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "onepod_hello.py"


def test_onepod_hello_prints_one_pod():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        capture_output=True, text=True, timeout=10, cwd=REPO_ROOT,
    )
    assert result.returncode == 0
    assert result.stdout == "one pod\n"
    assert result.stderr == ""
```
- `sys.executable` runs the script with the same interpreter as pytest, which matches
  `python scripts/onepod_hello.py` in CI and locally.
- Checking for exactly `"one pod\n"` means "prints exactly `one pod`": nothing else may be printed.
  The trailing newline comes from `print`.

## Out of scope
- No changes to `pyproject.toml`, README, CI, or any existing file or test.
- The plan folder `stories/ONEPOD-1/` is written by the platform, not by this build.

## Verification
From the repo root (`/workspace/play1-79db628f23`):
1. `python scripts/onepod_hello.py; echo "exit=$?"` → prints `one pod`, then `exit=0`.
2. `pytest tests/test_onepod_hello.py` → 1 passed.
3. `pip install -q -e ".[test]" && pytest` → the whole suite stays green (this is the canonical gate).
4. `git status --porcelain` → shows only `?? scripts/onepod_hello.py` and `?? tests/test_onepod_hello.py`.
