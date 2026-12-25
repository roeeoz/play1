## Summary

- `roeeoz/play1`: added `src/testbed_utils/greeting.py` with `greet(name)`, which returns `"Hello, <name>!"`, and one pytest test, `tests/test_qa_20261225_s3_greeting.py::test_greet`. Nothing else changed: no re-export from `__init__.py`, no CLI, no docs.
- Built as the plan says, with no departures.
- Verified locally: `pip install -q -e ".[test]" && pytest` gives 187 passed. The CI run on the merge request is the authoritative result.

## Log

- Read the plan, `.factory/testing.md` and the existing modules and tests. Nothing under `src/` defines `greet` already.
- Created `src/testbed_utils/greeting.py`: a module docstring and `greet(name: str) -> str` returning `f"Hello, {name}!"`. There is no default value and no trimming, as the plan says.
- Created `tests/test_qa_20261225_s3_greeting.py` with one test, `test_greet`, which asserts `greet("Ada") == "Hello, Ada!"`. It imports through the installed package, the same way the rest of the suite does.
- Ran, in the turn's virtualenv:
  - `pip install -q -e ".[test]"`
  - `pytest`: 187 passed.
  - `pytest tests/test_qa_20261225_s3_greeting.py -v`: 1 passed.
- The repository has no linter or formatter configured, per `.factory/testing.md`, so none was run.
- Removed the install and test leftovers (`.pytest_cache`, `*.egg-info`). The commit holds only the two new files.
- Commit: `feat(e419e9af): add greet(name) helper and its test`.
