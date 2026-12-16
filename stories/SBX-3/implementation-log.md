# SBX-3 — implementation log

## What changed
- `src/testbed_utils/textutils.py`: added `shout(text: str) -> str`, which returns `text.upper() + "!"`. It has a docstring with a `>>>` example, like the other helpers in the module.
- `src/testbed_utils/__init__.py`: re-exported `shout` and added it to `__all__` in alphabetical order, the same way the other helpers are exposed (as the plan says).
- `tests/test_textutils.py`: added `TestShout::test_basic` (`shout("hello world") == "HELLO WORLD!"`). This is the story's one unit test.

The build follows the plan exactly. Nothing else was touched: no README, CLI or docs changes, and no extra tests.

## Verification
I ran this in the turn's virtualenv, on Python 3.12, the same version CI uses:
- `pip install -q -e ".[test]" && pytest`: 172 passed.
- `pytest tests/test_textutils.py::TestShout -v`: 1 passed.
- `python -c "from testbed_utils import shout; print(shout('hi'))"` printed `HI!`.

The repo has no linter or formatter configured (see `.factory/testing.md`). The authoritative result is CI's run at the branch head.

## Check round 1: finding F-e666b5ce (note, left open on purpose)
The review pointed out that re-exporting `shout` from `testbed_utils/__init__.py` adds one name to the package's public API. The story's text doesn't ask for that; plan step 2 does. I left the code as it is:
- The developer approved the plan, and this session doesn't edit it.
- The story says to add `shout` "to src/testbed_utils", which is the package. Every other helper in the package is re-exported the same way.
- The re-export changes nothing else. `from testbed_utils.textutils import shout` works either way.

If the reviewer reads "Nothing else" strictly, removing the change is two lines in `src/testbed_utils/__init__.py`: the `shout` import on line 14 and `"shout"` in `__all__` on line 25. The test doesn't depend on them.
