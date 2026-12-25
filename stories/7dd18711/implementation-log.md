## Summary

- `roeeoz/play1`: added `src/testbed_utils/greeting_formats.py` with `salute(name="friend")` returning `"Good day, <name>."` (`salute()` with no name gives `"Good day, friend."`) and `shout(name)` returning `"HELLO, <NAME>!"` (the name upper-cased). Added `tests/test_greeting_formats.py`, which covers both functions.
- Departure from the plan, asked for by the developer in the story chat: `salute()` now defaults to `"friend"`. The plan had made `name` a required argument. Only a missing argument gets the default. A name passed explicitly is used as given, even when it is empty or `None` (`salute("")` gives `"Good day, ."`), which keeps the plan's "no handling of blank names". This differs from `s3_greeting.farewell`, which treats a blank name as missing. If blank names should also become `"friend"`, that is a one-line change plus a test, left for the developer to ask for. `shout(name)` still requires a name. Nothing else changed: no `__init__.py`, `pyproject.toml` or docs edits.
- Verified locally: `pip install -e ".[test]" && pytest` gave 193 passed after the platform merged `qa-20261225-s3-base` into the branch, including the 5 new tests. The CI run at the head commit is the authoritative result.

## Log

- Followed the plan as written. The module follows the style of `s3_greeting.py` (module docstring, `from __future__ import annotations`, doctest examples in the docstrings). The name is used as given, with no stripping and no default.
- Tests: `salute("Ada")`, `salute("ada")` (case kept), `shout("Ada")`, `shout("ada lovelace")` (whole name upper-cased).
- Ran the turn's virtualenv with `python -m pip install -e ".[test]"`, then `pytest` from the repo root: 190 passed. Running `pytest tests/test_greeting_formats.py` alone gave 4 passed.
- The repo has no linter or formatter configured (per `.factory/testing.md`), so none was run.

## Turn 2: default name for `salute()`

- The developer asked in the chat for `salute()` to default to `'friend'` when no name is given.
- Changed `salute(name: str)` to `salute(name: str = "friend")`, added a doctest example, and added `test_salute_defaults_to_friend` to `tests/test_greeting_formats.py`.
- Departure from the plan: the plan's decision that "`name` is a required argument" no longer holds for `salute`, at the developer's request. Only a missing argument gets the default. An explicitly passed empty string is still used as given (`"Good day, ."`), in line with the plan's "no handling of blank names".
- Ran `python -m pip install -e ".[test]"` in the turn's virtualenv, then `pytest`: 191 passed. `pytest tests/test_greeting_formats.py`: 5 passed. `python -m doctest src/testbed_utils/greeting_formats.py`: 3 passed.

## Turn 3: review finding F-c9272953

- The review noted that `salute()` falls back to `"friend"` only when the argument is left out, and that the Summary did not say so. The finding accepts either reading.
- Kept the narrow reading, which matches the approved plan ("no handling of blank names"). I asked the developer in the chat whether blank names should fall back too, and they have not answered yet. The Summary now states the chosen reading and its effect on `""` and `None`.
- No code change in this turn, so no new commit. The tests from turn 2 still stand: 191 passed.

## Turn 4: continued after a cancelled run

- No new request in the chat. The branch already holds everything asked for: the plan, plus the `"friend"` default. The platform merged `qa-20261225-s3-base` into the branch (`f82aea1`) with no conflict in this story's files.
- Re-ran `python -m pip install -e ".[test]"` and then `pytest` on the merged head: 193 passed. No code change, no new commit.
