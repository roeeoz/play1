# Plan — QA-20261225-S3 greeting helper

## Context
The story asks for a small greeting helper in the `testbed_utils` package, `greet(name)`, which returns `"Hello, <name>!"`, plus one pytest test for it, and nothing else.

## The change — `roeeoz/play1`
- **Create `src/testbed_utils/greeting.py`**: a module docstring and `def greet(name: str) -> str: return f"Hello, {name}!"`. It has no imports, no default for `name` and no trimming or blank-name fallback, because the story asks for none.
- **Create `tests/test_qa_20261225_s3_greeting.py`**: one test, `test_greet()`, that asserts `greet("Ada") == "Hello, Ada!"` and imports `from testbed_utils.greeting import greet`. The name only matches the other QA story tests already in `tests/`, such as `test_qa_20261223_s3_greeting.py`. Any name inside `tests/` would meet the story.

## Decisions
- `greet` is not re-exported from `src/testbed_utils/__init__.py`, and there is no `pyproject.toml` script entry, because the story says "Nothing else". `__init__.py` already leaves out some modules, such as `s3_greeting`. Their tests import from the submodule, for example `from testbed_utils.s3_greeting import farewell` in `tests/test_s3_greeting.py`.
- Existing code is left alone. Nothing already in the package does this job. `s3_greeting.py` only has `farewell(name="world")`, which returns `"goodbye, <name>"`. `hello.py` has `hello_world()`, which takes no argument and always returns `"Hello, world!"`. Nothing under `src/` defines `greet`.

## Tests
- Run `pip install -q -e ".[test]" && pytest` from the repo root. This is the gate in `.factory/testing.md`. The full suite must pass, including the new test.

## Left out
- No README or docs change, no CLI and no edge-case handling, because the story says "Nothing else".

## Unfinished dependencies
- None. The story names no linked blockers.

## Departures from the story
- None.
