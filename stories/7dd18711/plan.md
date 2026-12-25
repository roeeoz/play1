# Plan — QA-20261225-S3 greeting formats

## Context
The story asks for a small new module in `testbed_utils` with two greeting formatters, plus one pytest file covering both. Nothing else changes.

## The change — `roeeoz/play1`
1. **Create `src/testbed_utils/greeting_formats.py`** — a module docstring, `from __future__ import annotations`, and two functions (same style as `src/testbed_utils/s3_greeting.py`):
   - `salute(name: str) -> str` returns `f"Good day, {name}."`
   - `shout(name: str) -> str` returns `f"HELLO, {name.upper()}!"`
2. **Create `tests/test_greeting_formats.py`** — imports from `testbed_utils.greeting_formats` (checked in the repo: there is no `conftest.py` and no `sys.path` change under `tests/`, and the existing tests, e.g. `tests/test_hello.py` and `tests/test_s3_greeting.py`, import `from testbed_utils.<module> import ...` through the editable install; `pyproject.toml` sets `testpaths = ["tests"]`, so the new file is collected). Tests:
   - `salute("Ada") == "Good day, Ada."`
   - `shout("Ada") == "HELLO, ADA!"`
   - `shout("ada lovelace") == "HELLO, ADA LOVELACE!"` (the whole name is upper-cased)
   - `salute` keeps the name's case: `salute("ada") == "Good day, ada."`

## Decisions
- The name is used as given: no stripping, no default name, no handling of blank names. The story asks for none, and the sibling `s3_greeting.farewell` behaviour (strip, fall back to `world`) is not carried over.
- `name` is a required argument, as written in the story (`salute(name)`, `shout(name)`).
- `src/testbed_utils/__init__.py` is not changed. The new functions are imported from the module itself.

## Left out
- No CLI entry point, no `pyproject.toml` change, no README or docs change ("Nothing else").

## Verification
From the repo root: `pip install -q -e ".[test]" && pytest` (the gate in `.factory/testing.md`). The new test file and the rest of the suite must pass.
