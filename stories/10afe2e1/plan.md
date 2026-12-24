# Plan — e2e-openruns count_vowels

## Context
The story asks for a small text helper, `count_vowels(text: str) -> int`, in the existing
`testbed_utils.textutils` module. It counts the vowels a, e, i, o and u in upper and lower case. The story also asks for one small unit test. It leaves nothing open.

## What the repo already has (checked in the checkout)
- `src/testbed_utils/textutils.py` defines `slugify`, `truncate` and `word_count`, with `word_count` last.
  Every function has a docstring with one `>>>` example. The module already holds private module-level
  constants (`_SLUG_STRIP_RE`, `_SLUG_COLLAPSE_RE`).
- `tests/test_textutils.py` exists. It starts with
  `from testbed_utils.textutils import slugify, truncate, word_count`.
- `.factory/testing.md` names `pytest` as the only test command, run after `pip install -e ".[test]"`. The
  GitHub Actions `test` job runs the same commands.
- `pyproject.toml` sets `addopts = "-q"` with no `--doctest-modules`, so pytest does not run docstring examples.

## The change (repo `play1`)
- `src/testbed_utils/textutils.py`: add `count_vowels` after `word_count`. Add a module-level
  `_VOWELS = frozenset("aeiouAEIOU")` beside the existing private constants. Give the function a docstring with one
  example (`>>> count_vowels("Hello World")` → `3`), like its neighbours. Body:
  `return sum(1 for ch in text if ch in _VOWELS)`.
- `tests/test_textutils.py`: add `count_vowels` to the existing import line and add one test:
  `def test_count_vowels(): assert count_vowels("HELLO world, Aeiou!") == 8`. The string mixes upper and lower case and includes characters that are not vowels. The vowels are E, O, o, A, e, i, o, u, so the count is 8.

## Decisions
- **Only ASCII a/e/i/o/u count.** `y` and accented vowels (e.g. `é`) do not count. This follows the story's
  literal "a, e, i, o, u in either case", and it is the conservative reading.
- **The docstring example is documentation, not a second test.** Every function in the module has one, and
  pytest does not run them here (no `--doctest-modules`). The only added test is `test_count_vowels`.
- No input validation beyond the type hint, the same as `word_count`.

## Left out
- No README, CLI or other module changes. The story says "nothing else".
- No extra edge-case tests (empty string, unicode). The story asks for one small test.

## Verification
From the repo root, run `pip install -e ".[test]" && pytest`, the gate named in `.factory/testing.md`. All tests pass, including `test_count_vowels`.
