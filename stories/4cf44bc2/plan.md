# Plan: e2e-stop-turn claude slug helper

## Context
The story asks for one small, standalone Python helper `stop_slug_claude(text)` that lower-cases text and joins its words with hyphens, plus one pytest test. Nothing else. Merge request target: `e2e-stop-turn-base` (currently the same commit as `main`, 0cf15e6).

## Repository: play1-79db628f23

### Change
- **Create `src/testbed_utils/stop_slug_claude.py`**: a module docstring and one function
  `def stop_slug_claude(text: str) -> str`, returning `"-".join(text.lower().split())`.
- **Create `tests/test_stop_slug_claude.py`**: one test function importing
  `from testbed_utils.stop_slug_claude import stop_slug_claude` (the repo's tests import through the installed package, no `conftest.py`), asserting e.g. `stop_slug_claude("  Hello   Big World ") == "hello-big-world"`.

### Decisions
- **"Words" means whitespace-separated runs** (`str.split()` with no argument): runs of spaces, tabs and newlines become one hyphen, and leading/trailing whitespace is dropped. Punctuation is kept as-is (`"Hello, World!"` → `"hello,-world!"`), because the story says only lower-case and hyphen-join.
- **The test is a single, non-parametrized test function**, so it stays "one pytest test".
- **Not the same as `textutils.slugify`** (`src/testbed_utils/textutils.py:16`), which also strips non-ASCII and punctuation. The story asks for its own file with this narrower behaviour, so `slugify` is not reused or changed.
- **Not exported from `testbed_utils/__init__.py`**: the story says "nothing else", so callers import it from the module.

### Tests
- The one test in `tests/test_stop_slug_claude.py` (above). The repo's gate (`pytest` from the root after `pip install -e ".[test]"`, per `.factory/testing.md`) runs it with the rest of the suite.

### Left out
- No `__init__.py` export, README, CLI entry point, or changes to `slugify`.
