## Summary

- `play1`: added `initials(name: str) -> str` to `src/testbed_utils/textutils.py` (strips the name, splits on whitespace, joins the upper-cased first letter of each word; `"ada lovelace"` → `"AL"`, empty input → `""`), with a `>>>` docstring example like the module's other helpers.
- One unit test, `TestInitials.test_basic` in `tests/test_textutils.py`.
- No departures from the plan. As the plan says, `initials` is not exported from `testbed_utils/__init__.py` (the story names only `textutils.py`); adding it there is a two-line follow-up if wanted.
- Verified locally: `pip install -e ".[test]"` then `pytest` gave 128 passed. Neither this branch nor the target branch has a `.github/` CI folder, so no provider check is expected on the merge request.

## Log

- Built in the turn's virtualenv with the repo's own setup (`pip install -e ".[test]"`), from `.factory/testing.md` and the README.
- `pytest`: 128 passed in 2.52s.
- `python -m doctest src/testbed_utils/textutils.py`: 5 passed, which includes the new example. Doctests are not part of the pytest config, so this was only a manual check.
- No linter or formatter is configured in the repository.
