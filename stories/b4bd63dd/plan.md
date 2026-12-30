# Plan — QA-20261230-S4-C: count_vowels

## Context
The story asks for a `count_vowels(text)` helper in `testbed_utils`, with tests.
The developer added: upper-case vowels count too. Target branch for the merge
request: `qa-20261230/s4-base` (neither file exists there yet).

## The change — repository `play1-79db628f23`
- **Create `src/testbed_utils/qa_s4c.py`**: module docstring and one function
  `count_vowels(text: str) -> int` returning how many characters of `text` are
  one of a, e, i, o, u, upper or lower case (`A E I O U` count too). Implementation:
  `sum(1 for ch in text if ch in "aeiouAEIOU")` — direct membership, not
  `text.lower()`, because Unicode lower-casing turns `"İ"` (U+0130) into `i` +
  a combining dot and would count it.
- **Create `tests/test_qa_s4c.py`**: imports `from testbed_utils.qa_s4c import
  count_vowels` (installed package, as the rest of the suite does).

## Decisions
- Case-insensitive, per the developer's instruction.
- Only the five ASCII vowels; `y` is not a vowel, and accented letters (é, ü …)
  are not counted — the story names exactly a, e, i, o, u.
- Empty string returns 0. No type checks beyond the `str` annotation.
- `src/testbed_utils/__init__.py` is not changed (sibling `qa_s4b.py` is not
  re-exported either).

## Tests (`tests/test_qa_s4c.py`)
- lower-case text: `count_vowels("hello world") == 3`
- upper-case and mixed: `count_vowels("AEIOU") == 5`, `count_vowels("HeLLo") == 2`
- no vowels / `y`: `count_vowels("rhythm") == 0`
- empty string: `count_vowels("") == 0`
- non-letters ignored: `count_vowels("a1!e ") == 2`
- non-ASCII letters not counted: `count_vowels("éü") == 0`, `count_vowels("İ") == 0`

The repository gate (`pytest`, per `.factory/testing.md`) runs after the build.

## Left out
- No word counting, although the title says "word count": the description asks
  for `count_vowels` only and says "Nothing else".
- No change to `qa_s4b.py` / `slug_words` on the base, README, CLI or `__init__.py`.

## Departures from what was asked
- Counts upper-case vowels as well — the developer asked for it; the story text
  alone did not say.
