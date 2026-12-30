## Summary

- Adds `count_vowels(text)` in `src/testbed_utils/qa_s4c.py`: counts the characters of a text that are a, e, i, o or u, upper or lower case.
- Only those five ASCII letters count, and the text is not normalised first. `y` and precomposed accented letters (é, ü, İ) do not count. A decomposed accented vowel (`e` + U+0301) counts once, for its `e`.
- Tests in `tests/test_qa_s4c.py`. Nothing else changed.

## Build

- Followed the plan as written: `sum(1 for ch in text if ch in "aeiouAEIOU")`. It checks each character directly and does not call `text.lower()`, so `"İ"` is not counted.
- Upper-case vowels count because the developer asked for it during planning. The story text does not say either way.
- The title says "word count", but the description asks only for `count_vowels` and says "Nothing else", so there is no word counting.
- `__init__.py`, `qa_s4b.py`, the README and the CLI are unchanged.

## Verification

- Installed the package with `pip install -e ".[test]"` in the turn's virtualenv and ran `pytest tests/test_qa_s4c.py`: 7 passed.
- Did not run the full suite: the later test step runs it.
- There are no screenshots: this is a library function with no UI.

## Review round 1

- Finding F-362ca9fa (note): the docstring said accented letters are not counted, but a decomposed accented vowel (`"e\u0301"`) is counted for its base `e`. The behaviour stays as it is, because the story names exactly a, e, i, o, u and the plan checks each character as it is. I fixed the docstring to say the text is not normalised and that a decomposed vowel counts once. I added `test_decomposed_accent_counts_its_base_vowel` to pin that behaviour. Nothing is left open.
