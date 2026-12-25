## Summary

- `roeeoz/play1`: added `src/testbed_utils/farewell.py` with `farewell(name="friend")` → `"Goodbye, <name>."` and `wave(name)` → `"BYE, <NAME>!"` (name upper-cased), and `tests/test_farewell.py` covering both, including a lowercase input to `wave` and the default name.
- Nothing else changed: no `__init__.py` re-export, and `s3_greeting.py` (which has its own, different `farewell`) is left alone. One departure from the plan, asked for by the developer in the story chat: `farewell()` defaults to `"friend"` (the plan and the story said no default name).
- Verified locally: `pip install -q -e ".[test]" && pytest` gives 197 passed. The module's doctests pass too. The repo has no linter or formatter configured.

## Log

- Built the module exactly as the plan's step 1 describes: no default name, no stripping, `from __future__ import annotations`, docstrings in the style of `s3_greeting.py`.
- Wrote the three assertions from the plan's step 2 in `tests/test_farewell.py`.
- Ran the gate in the turn's virtualenv, `pip install -q -e ".[test]" && pytest`: 196 passed in 1.48s. Ran `python -m doctest src/testbed_utils/farewell.py`: 2 passed.

### Turn 3: default name for `farewell()` (asked for in the story chat)

- Before this turn the run had been canceled. The code was already committed in `a61c3f4`. This log had been written but not yet saved by the platform.
- The developer asked to "go on, and make farewell() default to 'friend'". `farewell(name: str = "friend")` now returns `"Goodbye, friend."` when called with no argument. Added a doctest and `test_farewell_defaults_to_friend`. `wave()` is unchanged and still requires a name.
- Departure from the plan: its *Decisions* section said "No default name". The developer's request in the chat overrides that.
- Ran `pip install -q -e ".[test]" && pytest`: 197 passed. Ran `python -m doctest src/testbed_utils/farewell.py`: 3 passed.
