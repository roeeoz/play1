# ELT-1 — implementation log

## What changed

`slugify` now **keeps non-ASCII letters as they are** (the option the developer chose in the plan): `"Café au Lait"` → `café-au-lait`, `"שלום עולם"` → `שלום-עולם`.

**Behaviour change for callers:** slugs of accented titles change (`cafe-au-lait` → `café-au-lait`), and `slugify` no longer promises ASCII output. The developer accepted this when approving the plan.

- `src/testbed_utils/textutils.py`: added the private helper `_slug_char`. It keeps letters and combining marks (Unicode category M) and gives every other character today's per-character NFKD → ASCII → punctuation-strip path. `slugify` NFC-composes the kept text, then strips, lowercases and collapses as before. Updated the docstring and added a `slugify("Café")` → `'café'` example. `_SLUG_STRIP_RE` and `_SLUG_COLLAPSE_RE` are unchanged.
- `tests/test_textutils.py` (`TestSlugify`): renamed `test_strips_accents` to `test_keeps_accents`, with the new expected value. Added tests for Hebrew, niqqud, other scripts (ß, Cyrillic, Greek), Devanagari vowel signs, decomposed vs precomposed input, compatibility letters (`ﬁ`, full-width), and non-letters behaving as before (`™`, `²`, `½`, `①`, Arabic-Indic digits).
- Two exhaustive checks over U+0080–U+10FFFF, with surrogates skipped:
  - `test_every_letter_is_kept` (done-when 1): every letter gives exactly `NFC(c).lower()`.
  - `test_every_other_character_unchanged` (done-when 2): every character that is neither a letter nor a mark gives the same slug as the previous `slugify`, which is kept verbatim in the test module as `_previous_slugify`.

No other function, module, `__init__.py`, `pyproject.toml` or README changed, and no dependency was added.

## Departures from the plan

None. One detail: in `test_decomposed_input_matches_precomposed` the decomposed input is written as `"Café"`, with the escape. A literal would look the same as the precomposed form, and an editor could silently normalise it.

## What was run

- **Before the change:** the 8 new letter tests failed against the current code. The two non-letter checks passed, as intended, since they assert unchanged behaviour.
- **After the change:** `pip install -q -e ".[test]" && pytest` (the repo gate, in the turn's virtualenv on Python 3.14.6) passed the full suite, 168 tests.
- **Python 3.12.13 (CI's version):** `uv run --no-project --python 3.12 --with pytest --with-editable . pytest` passed the full suite.
- **Doctests:** `python -m doctest -v src/testbed_utils/textutils.py` passed 4 of 4.

## Not verified

- The exhaustive checks depend on the Unicode database of the interpreter they run on. They pass on Python 3.12 and 3.14. A different Python could classify some code points differently, but the tests compare against that same interpreter's own data, so they stay consistent with it.
