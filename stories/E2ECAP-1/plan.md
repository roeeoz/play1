# E2ECAP-1 — add a vowel counter helper

## Context
The story asks for `count_vowels(text)` in `src/testbed_utils/textutils.py`: the number of English vowels (a, e, i, o, u, either case) in the text. Acceptance: `""` → 0, `"Halo"` → 2, tests in `tests/test_textutils.py`.

What is there today (checked in the checkout): `textutils.py` holds `slugify`, `truncate`, `word_count`, `shout`, `whisper` and `reverse_text`, with its private constants (`_SLUG_STRIP_RE`, `_SLUG_COLLAPSE_RE`) after the imports at the top. `tests/test_textutils.py` exists, imports every helper on one line (`from testbed_utils.textutils import reverse_text, shout, ...`) and has one `Test<Name>` class per helper.

## The change — `play1`
- `src/testbed_utils/textutils.py`:
  - At the top, below `_SLUG_COLLAPSE_RE`, add `_VOWELS = frozenset("aeiouAEIOU")`.
  - At the end of the module, add:
    ```python
    def count_vowels(text: str) -> int:
        """Count the English vowels (a, e, i, o, u, either case) in *text*.

        >>> count_vowels("Halo")
        2
        """
        return sum(1 for ch in text if ch in _VOWELS)
    ```
    The `>>>` example follows the module's existing docstrings (`word_count`, `reverse_text` and others have one). It is documentation only: the pytest config (`pyproject.toml`, `addopts = "-q"`) does not collect doctests, so the tests below are the real tests.
- `tests/test_textutils.py`: add `count_vowels` to the existing import line (kept alphabetical) and add a `TestCountVowels` class at the end.

## Decisions
- Signature `count_vowels(text: str) -> int`, as the story names it.
- Only the ten letters `aeiouAEIOU` count, which is the story's list taken literally. As a result, `y` and accented letters (`é`) are not counted. No Unicode normalisation is done, unlike `slugify`. No tests pin this behaviour, because the story says nothing about those inputs.

## Tests (`tests/test_textutils.py`, class `TestCountVowels`)
- `test_empty`: `count_vowels("") == 0` (acceptance)
- `test_halo`: `count_vowels("Halo") == 2` (acceptance)
- `test_mixed_case`: `count_vowels("AEIOU aeiou") == 10`. This covers the story's "either case".

## Verification
`pip install -q -e ".[test]" && pytest` from the repo root. This is the `local-test-gate` named in `.factory/testing.md`; `pyproject.toml` defines the `test` extra (`pytest>=8`).

## Departures from the story
- One test beyond the two acceptance cases (`test_mixed_case`), because it is the only check of the story's "either case".

## Left out
- No README change and no CLI command. The story asks only for the helper and its tests.
