# Plan — e2e-stop-turn sandbox slug helper

## Context
The story asks for one small, standalone helper `stop_slug_sandbox(text)` that lower-cases text and joins its words with hyphens, in its own file with one pytest test. Repository: `play1-79db628f23` (package `testbed_utils`, src layout, pytest gate per `.factory/testing.md`). Merge request targets `e2e-stop-turn-base` (currently identical to `main` at `0cf15e6`).

## The change (play1-79db628f23)
- **Create `src/testbed_utils/stop_slug_sandbox.py`** — module docstring, `from __future__ import annotations`, and:
  ```python
  def stop_slug_sandbox(text: str) -> str:
      """Lower-case *text* and join its words with hyphens."""
      return "-".join(text.lower().split())
  ```
- **Create `tests/test_stop_slug_sandbox.py`** — one test:
  `from testbed_utils.stop_slug_sandbox import stop_slug_sandbox`;
  `assert stop_slug_sandbox("  Hello   Big World ") == "hello-big-world"` (covers lower-casing, multiple/leading/trailing whitespace).

## Decisions
- **"Words" = `str.split()`** (any whitespace run; leading/trailing ignored; empty input → `""`). Punctuation is kept as-is — the story asks only for lower-casing and hyphen-joining.
- **Does not reuse `textutils.slugify`** (`src/testbed_utils/textutils.py:16`): it also strips accents and punctuation, which the story does not ask for, and the story requires its own new file.
- Imported by its module path; not added to `testbed_utils/__init__.py` exports (story says "Nothing else").

- The module docstring and `from __future__ import annotations` follow the convention of the other helper modules (e.g. `textutils.py`, `dateutils.py`).

## Tests
- Exactly one test function (the story asks for one test; no extra cases such as empty input). It is the single test above in `tests/test_stop_slug_sandbox.py`; it runs under the repository's `pytest` gate (`pip install -e ".[test]" && pytest`).

## Left out
- No `__init__.py` re-export, no README/docs changes, no CLI entry point, no Unicode/punctuation normalisation.
