## Summary

- **roeeoz/play1:** new module `src/testbed_utils/wordstats.py` with `word_counts(text) -> dict[str, int]`: words compared without case, punctuation around a word dropped, an apostrophe (`'` or `’`) inside a word kept (`don't`), ordered by count (descending) then alphabetically (accents ignored when comparing), `{}` for an empty text.
- `docs/modules.md` lists `wordstats`, which `scripts/check_modules.py` (the modules test layer) requires.
- New tests in `tests/test_wordstats.py` cover each acceptance criterion.
- Two departures from the plan, both made in the review round: the typographic apostrophe `’` also joins the parts of a word and is counted as `'` (so `don’t` and `don't` are one word), and combining marks (accents in decomposed text, `İ` once lower-cased, Hebrew niqqud, vowel signs) stay inside a word. Text is NFC-normalised, so decomposed and composed `résumé` count as one word. To do this the regex became a small character scanner.
- Three invisible characters stay inside a word when they have letters on both sides: ZWNJ (U+200C), ZWJ (U+200D) and the soft hyphen (U+00AD). No other format character does, so a zero width space (U+200B) separates words. Soft hyphens are dropped from the counted word, and ZWNJ and ZWJ are kept.
- Left for the reviewer: hyphens and underscores split words (`well-known` counts as `well` + `known`), and digits count as words.
- Not run here: the full `pytest` suite. It runs after the session, as `.factory/testing.md` says.

## Log

- Installed the repo into the turn's virtualenv with `pip install -e ".[test]"`.
- Added the module, the docs line and the tests, as `plan.md` describes.
- `pytest tests/test_wordstats.py`: 8 passed. The module's doctest (`python -m doctest`) passed. `python scripts/check_modules.py`: "every module is listed".
- Ran it by hand: `word_counts("'Tis the end -- don't! The END, isn't it?")` gave `{'end': 2, 'the': 2, "don't": 1, "isn't": 1, 'it': 1, 'tis': 1}`. A leading apostrophe counts as punctuation around the word, so `'Tis` becomes `tis`.
- The repo configures no formatter or linter.

### Review round 1

- F-50f25180 (the typographic `’` split words): fixed, departing from the plan's ASCII-only decision. The story says that an apostrophe inside a word is part of it, and `’` is an apostrophe. `’` joins only when a letter or digit follows it, so a closing quote after a word is still stripped. Tests: `don’t`, and `‘yes’`.
- F-10a33c4e (combining marks split words): fixed. The text is NFC-normalised after lower-casing, and a combining mark (Unicode category M) continues a word. Python's `re` has no `\p{M}`, so `_words` scans the characters instead of using a regex. Tests: `İstanbul`, decomposed vs composed `résumé`, `שָׁלוֹם`.
- F-d289b2d1 (the ordering test passed without sorting): fixed. The input is now `"d c a b a b a"`, which fails without a sort or without the alphabetical tie-break.
- `pytest tests/test_wordstats.py`: 13 passed. The doctest and `scripts/check_modules.py` passed. Ran it by hand: `rock'n'roll` stays one word, `x'` and `'y` lose their apostrophes, and `İstanbul` and `שָׁלוֹם` are each one word.

### Review round 2

- F-1f452595 (ZWNJ and the soft hyphen split words): fixed. A Unicode `Cf` character with a letter or digit after it now continues a word, the same rule as the apostrophe. A trailing one is not part of the word. U+00AD is removed from the counted word, so `infor\u00admation` counts as `information`. ZWNJ and ZWJ are kept, because they change how Persian is spelled. Tests: Persian `می‌خواهم کتاب‌ها` gives two words, the soft hyphen case, and a trailing ZWNJ.
- `pytest tests/test_wordstats.py`: 16 passed. The doctest passed.

### Merge request review (thread on `wordstats.py` line 26)

- The reviewer asked that U+200B, the zero width space, separate words rather than join them, and that only ZWNJ, ZWJ and the soft hyphen be accepted. Fixed: the Unicode category `Cf` check is replaced by an explicit set, `_INVISIBLE_JOINERS` = U+200C, U+200D, U+00AD. New tests: `one\u200btwo` gives two words, and `a\u200db` gives one.
- `pytest tests/test_wordstats.py`: 18 passed. The doctest passed.
