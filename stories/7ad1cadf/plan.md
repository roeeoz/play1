# Plan: e2e-stop-turn native slug helper

## Context
The story asks for a small standalone helper, `stop_slug_native(text)`, that lower-cases text and joins its words with hyphens. It goes in its own new module with one pytest test. Target branch: `e2e-stop-turn-base`, which currently matches `main` (0cf15e6). Neither file exists there yet.

## The change: repository `play1-79db628f23`
- **Create `src/testbed_utils/stop_slug_native.py`.** It holds a module docstring and a single function:
  ```python
  def stop_slug_native(text: str) -> str:
      return "-".join(text.lower().split())
  ```
  It has type hints and a docstring with a doctest example (`"Hello Big World"` → `"hello-big-world"`), following the style of `src/testbed_utils/textutils.py`.
- **Create `tests/test_stop_slug_native.py`.** It holds one test, `test_stop_slug_native`, which imports `from testbed_utils.stop_slug_native import stop_slug_native` (the installed `src/` layout; no conftest) and asserts that `stop_slug_native("  Hello   Big World ") == "hello-big-world"`. That one assertion covers lower-casing, joining with hyphens, and collapsing and trimming whitespace.

## Decisions
- **What counts as a "word":** whitespace-separated tokens, using `str.split()` with no arguments. This matches `word_count` in `textutils.py`. Punctuation is kept and accents are not stripped, which is the "native" behaviour and differs from the existing `slugify`.
- **Not reusing `textutils.slugify`:** the story asks for exactly "lower-case and join words with hyphens" in its own file. `slugify` also removes punctuation and non-ASCII characters, so it is a different function.
- **Empty or whitespace-only input** returns `""`. This follows from `split()` and needs no special case.

## Tests
- The new `tests/test_stop_slug_native.py`. The repository gate (`pytest`, per `.factory/testing.md`) runs it after the build.
- The docstring example is documentation only. pytest does not collect doctests here (`pyproject.toml` sets `addopts = "-q"` with no `--doctest-modules`), so the story's "one pytest test" still holds. Write the example's output exactly as the REPL prints it: `'hello-big-world'`.

## Where this departs from the story
- Leading, trailing and repeated whitespace is trimmed and collapsed, a consequence of `str.split()`. The story says only "joins its words with hyphens", and this is the plan's reading of it.

## Left out
- `stop_slug_native` is not exported from `src/testbed_utils/__init__.py`, and README and pyproject are not changed. The story says "Nothing else".
- There is no CLI entry point and no Unicode or punctuation handling.
