## Summary
- `play1`: added `title_case(text: str) -> str` to `src/testbed_utils/textutils.py`. It upper-cases the first character of each whitespace-separated word and leaves everything else as it is, whitespace runs included. It uses a precompiled regex `_WORD_START_RE`, placed next to the module's other patterns.
- `play1`: added one unit test, `tests/test_textutils.py::TestTitleCase::test_capitalizes_first_letter_keeps_rest`.
- Departure from the story, decided in the plan: the code capitalizes the first *character* of each word, not the first *letter*. So `"2nd"` and `"(hi"` stay unchanged, and `"foo-bar"` becomes `"Foo-bar"`.
- Not re-exported from the `testbed_utils` package, on purpose: `from testbed_utils import title_case` fails, while `slugify`, `truncate` and `word_count` can be imported that way. The plan's reason for this was wrong (see the log), but the story says "Nothing else", and the two most recent textutils helpers, `truncate_middle` (#338) and `is_palindrome` (#339), were not exported either. If you want the export, add it to `src/testbed_utils/__init__.py` (the import and `__all__`).
- Brought up to date with `e2e-open-runs/upgrade` by a merge commit. Two merges were needed. Their conflicts, with `is_palindrome` (#339) and then `count_vowels` (#337), were resolved by keeping both sides each time. Verified locally after the second merge: `pytest` gives 131 passed. The platform's CI run at the head commit is the record of the result.

## Log
- Built exactly as the plan says, with no departures from the plan. The only change outside it is that the test file's import is now wrapped over several lines, because the added name made it too long.
- Ran `pip install -e ".[test]"` in the turn's virtualenv, then `pytest`: 128 passed.
- Ran `pytest --collect-only`: the only new item is `TestTitleCase::test_capitalizes_first_letter_keeps_rest`. Nothing is collected from `textutils.py`, so the docstring `>>>` stays.
- Ran `python -m doctest src/testbed_utils/textutils.py`: all 5 examples pass, including the new one.
- Checked by hand: `foo-bar` → `Foo-bar`; `2nd (hi` → unchanged; `" a\tb\n"` → `" A\tB\n"`; `""` → `""`; `élan` → `Élan`.
- The repository configures no linter or formatter (per `.factory/testing.md`), so none was run.

## Round 2: review finding F-482c5b65 (title_case not re-exported)
- What the finding gets right: the plan's "Left out" section says the other textutils helpers are not re-exported either, and that is wrong. `src/testbed_utils/__init__.py` imports `slugify`, `truncate` and `word_count` and lists them in `__all__`. Only `truncate_middle` is left out.
- Left as it is, with no code change. The story says "Nothing else", and the finding itself says the export should not be added unless someone asks for it. The latest helper added to textutils (`truncate_middle`, #338, a "Nothing else" story from the same series) was not exported either. So leaving `__init__.py` alone is within scope and matches the latest precedent. Whether to export it is the reviewer's call; doing so takes one line in the import and one entry in `__all__`.

## Round 3: conflict with the base branch
- The platform merged `e2e-open-runs/upgrade` into the work branch. The merge stopped on conflicts in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`, because `is_palindrome` (#339) was added at the same spot as `title_case`.
- Resolved by keeping both sides:
  - In `textutils.py`, `is_palindrome` comes first, then `title_case`.
  - In the test file's import, the names are in alphabetical order: `is_palindrome, slugify, title_case, ...`.
  - In the test file, `TestIsPalindrome` comes first, then `TestTitleCase`.
- Neither function was changed. After the merge, the work branch's diff against the base touches only `title_case`, its regex, its test and the plan folder.
- Ran after the merge, in a fresh turn virtualenv: `pip install -e ".[test]"`, then `pytest` gave 129 passed, and `python -m doctest src/testbed_utils/textutils.py` passed.

## Round 4: finding F-482c5b65 raised again
- No code change. The finding's facts and its own advice are the same as in round 2. The merge in round 3 brought in `is_palindrome` (#339), and it is not re-exported from `src/testbed_utils/__init__.py` either. So now both of the latest "Nothing else" textutils stories leave the package exports alone. The finding stays open for the reviewer to decide; adding the export takes one line in the import and one entry in `__all__`.

## Round 5: second conflict with the base branch
- The platform merged `e2e-open-runs/upgrade` into the work branch again, this time bringing in `count_vowels` (#337). The merge conflicted in `src/testbed_utils/textutils.py` and `tests/test_textutils.py`:
  - the base's `_VOWELS` constant sat next to `_WORD_START_RE`;
  - `count_vowels` was added at the same spot as `title_case`;
  - `TestCountVowels` was added at the same spot as `TestTitleCase`.
- Resolved by keeping both sides, with the base's code first: `_VOWELS` then `_WORD_START_RE`, `count_vowels` then `title_case`, `TestCountVowels` then `TestTitleCase`. The test import was merged by git without a conflict and is still in alphabetical order. No code from either side was changed.
- Ran after the merge: `pip install -e ".[test]"`, then `pytest` gave 131 passed, and `python -m doctest src/testbed_utils/textutils.py` passed. The branch now contains `origin/e2e-open-runs/upgrade`. Against the base, it changes only `title_case`, its regex, its test and the plan folder.
- `count_vowels` is not re-exported from `__init__.py` either, which is one more precedent for finding F-482c5b65 (see rounds 2 and 4).

## Round 6: finding F-482c5b65 raised a third time
- No code change, for the same reasons as rounds 2 and 4. The story says "Nothing else". The finding itself says the export should be added only if someone asks. And none of the three most recent textutils helpers in the base (`truncate_middle` #338, `is_palindrome` #339, `count_vowels` #337) is re-exported from `src/testbed_utils/__init__.py`. This is left for the reviewer to decide: adding the export takes one line in the import and one entry in `__all__`.
