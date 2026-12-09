# PLAY-198 — `initials()` in the text helpers

## Context

Story PLAY-198 asks for a new pure text helper, `initials(text: str) -> str`, in
`src/testbed_utils/textutils.py`: the first letter of each whitespace-separated
word, upper-cased, joined with nothing between them. It must be exported beside
the other text helpers and covered in `tests/test_textutils.py`. Nothing else in
the repository changes. Target branch: `e2e-test-layers-20261209`; work branch:
`halo/feat/play-198-20261209-092220`.

## Changes (three files, nothing else)

1. **`src/testbed_utils/textutils.py`** — append after `word_count`, following
   the existing style (type hints, docstring with a doctest example):

   ```python
   def initials(text: str) -> str:
       """Return the upper-cased first letter of each whitespace-separated word.

       >>> initials("ada lovelace")
       'AL'
       """
       return "".join(word[0].upper() for word in text.split())
   ```

   `str.split()` with no argument splits on any run of whitespace and drops
   leading/trailing whitespace, exactly as `word_count` already does, so
   `"  grace   brewster hopper "` → `["grace", "brewster", "hopper"]` and `""`
   → `[]` → `""`. Every word from `split()` is non-empty, so `word[0]` is safe.

2. **`src/testbed_utils/__init__.py`** — "exported beside the other text
   helpers": the existing helpers are exported only here (checked:
   `textutils.py` has no `__all__` of its own; `__init__.py` imports
   `slugify, truncate, word_count` from it and lists them in `__all__`). Extend
   the existing import to
   `from testbed_utils.textutils import initials, slugify, truncate, word_count`
   and add `"initials"` to `__all__` in its alphabetical position (between
   `"humanize_delta"` and `"is_weekend"`). This is required by the acceptance
   criterion, so it is within "nothing else changes".

3. **`tests/test_textutils.py`** — import `initials` alongside the others and
   add a `TestInitials` class (same style as `TestWordCount`) with exactly the
   three acceptance cases:
   - `test_basic`: `initials("ada lovelace") == "AL"`
   - `test_extra_whitespace`: `initials("  grace   brewster hopper ") == "GBH"`
   - `test_empty`: `initials("") == ""`

## Decisions and assumptions

- "First letter" is taken as the first character of each word (no filtering of
  punctuation or digits), so e.g. `initials("(ada) 3d")` returns `"(3"`. The
  story's examples and acceptance criteria only use words that start with a
  letter, and give the same result under either reading; first-character is
  the plainest reading of "the first letter of each whitespace-separated word"
  and matches `word_count`'s notion of a word. Skipping non-letters would be
  extra behaviour the story does not specify (e.g. what a word with no letter
  yields). This departure from the literal wording is flagged for the MR
  reviewer; changing it later is a one-line change.
- Doctest: every existing helper in `textutils.py` (`slugify`, `truncate`,
  `word_count`) carries a `>>>` example in its docstring, so `initials` does
  too, for consistency. It is not an extra test: pytest's config is
  `testpaths = ["tests"]` with no `--doctest-modules`, and no test runs
  `textutils`' doctests (only `test_numutils.py` / `test_hello.py` run their
  own modules' doctests). The tests stay exactly the three story cases.
- `.upper()` is plain Python `str.upper()`; no Unicode normalisation (unlike
  `slugify`) since the story does not ask for it.
- README is not touched (story: nothing else changes).
- No changes to the plan folder beyond what the platform writes.

## Verification

From the repo root (per `.factory/testing.md`):

- `pip install -q -e ".[test]"` — the repo's documented local gate
  (`.factory/testing.md`, and the CI `test` job). Needed: the package is not
  installed in the pod, and the `src/` layout means tests import it only
  through the installed distribution. If the pod has no index access, report
  that and rely on the CI `test` job at the MR head, which is the
  authoritative run for this layer anyway.
- `unit` layer: `pytest tests/test_textutils.py tests/test_numutils.py tests/test_dateutils.py`
- `package` layer: `pytest` (full suite)
- Quick check: `python -c "from testbed_utils import initials; print(initials('ada lovelace'))"` → `AL`
- `git diff --stat` shows only the three files above.
