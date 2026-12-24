## Summary
- `play1`: added `title_case(text: str) -> str` to `src/testbed_utils/textutils.py`. It upper-cases the first character of each whitespace-separated word and leaves everything else as it is, whitespace runs included. It uses a precompiled regex `_WORD_START_RE`, placed next to the module's other patterns.
- `play1`: added one unit test, `tests/test_textutils.py::TestTitleCase::test_capitalizes_first_letter_keeps_rest`.
- Departure from the story, decided in the plan: the code capitalizes the first *character* of each word, not the first *letter*. So `"2nd"` and `"(hi"` stay unchanged, and `"foo-bar"` becomes `"Foo-bar"`.
- Not re-exported from the `testbed_utils` package, on purpose: `from testbed_utils import title_case` fails, while `slugify`, `truncate` and `word_count` can be imported that way. The plan's reason for this was wrong (see the log), but the story says "Nothing else", and `truncate_middle` (#338) was not exported either. If you want the export, add it to `src/testbed_utils/__init__.py` (the import and `__all__`).
- Verified locally: `pytest` gives 128 passed. The platform's CI run at the head commit is the record of the result.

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
