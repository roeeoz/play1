# SBX-5 — e2e-drill-c: add a title helper

## Context
Story: "Add headline(text) to src/testbed_utils: returns the text in title case. One unit test. Nothing else."

I checked the code at `0556446`:
- The text helpers live in `src/testbed_utils/textutils.py`: `slugify`, `truncate` and `word_count`. Each has a one-line `>>>` example in its docstring. `re` is already imported there.
- Their tests are in `tests/test_textutils.py`, one class per helper. The import line is `from testbed_utils.textutils import slugify, truncate, word_count`.
- `src/testbed_utils/__init__.py` re-exports every public helper. It has `from testbed_utils.textutils import slugify, truncate, word_count` and an alphabetical `__all__` list.
- Pytest config in `pyproject.toml` is `testpaths = ["tests"]` and `addopts = "-q"`. There is no `--doctest-modules` and no `conftest.py`, so docstring examples are **not** collected as tests.

## Changes (3 files)

The first file changed is `src/testbed_utils/textutils.py`.

1. **`src/testbed_utils/textutils.py`**: add after `word_count`:
   ```python
   _WORD_RE = re.compile(r"\S+")


   def headline(text: str) -> str:
       """Return *text* in title case.

       Each whitespace-separated word gets an upper-case first character and
       lower-case rest; whitespace is kept exactly as given.

       >>> headline("they're  big WORLD")
       "They're  Big World"
       """
       return _WORD_RE.sub(lambda m: m[0][:1].upper() + m[0][1:].lower(), text)
   ```
   - We don't use `str.title()`. It capitalises the letter after an apostrophe ("They'Re"), which is not title case.
   - We don't use `string.capwords()`. It collapses runs of whitespace.
   - Put `_WORD_RE` with the other module-level regexes near the top (`_SLUG_STRIP_RE`, `_SLUG_COLLAPSE_RE`).
   - The docstring example follows the module's style. It does not run as a test, because doctests are not collected (see Context). So it does not count against "One unit test".

2. **`src/testbed_utils/__init__.py`**: add `headline` to the `textutils` import line, and add `"headline"` to `__all__` in alphabetical order (between `"extract_fields"` and `"hello_world"`).
   - The story says "add to src/testbed_utils", and every sibling helper is importable from the package. So `from testbed_utils import headline` should work too. This is part of adding the function, not extra scope.

3. **`tests/test_textutils.py`**: add `headline` to the existing import line and add exactly one test:
   ```python
   class TestHeadline:
       def test_title_cases_words(self):
           assert headline("hello they're  big WORLD") == "Hello They're  Big World"
   ```
   This one assertion covers capitalisation, lowercasing the rest of a word, the apostrophe and the kept spacing.

## Out of scope ("Nothing else")
No README, CLI, version or other changes.

## Verification
- **Primary:** from the repo root, run `pip install -q -e ".[test]" && pytest`, as `.factory/testing.md` gives it. The full suite should pass, including `TestHeadline::test_title_cases_words`.
- **Secondary:** the platform opens the merge request. The CI `test` job then runs the same `pytest` on it.
