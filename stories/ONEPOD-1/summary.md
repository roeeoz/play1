# ONEPOD-1: a one-pod greeting script (plan summary)

## 1. Your choice
None.

## 2. Decided differently from what was asked
None. The plan does what the story asks and nothing more.

## 3. What changes for people
- Anyone with a checkout can run `python scripts/onepod_hello.py`. It prints `one pod` and exits 0.
- The test suite gets one more test, and CI runs it with the rest of the suite.
- Nothing changes for users of the installed package: it gets no new command and no new entry point.

## 4. Decisions and assumptions
**Decisions**
- **Plain standard-library script, not installed.** The script has no imports. It is not registered as a command in `pyproject.toml`, because the story allows no other file changes. Not chosen: putting the logic in the `testbed_utils` package.
- **Exact output check.** The test requires the output to be exactly `one pod` plus the newline that `print` adds, an exit code of 0, and nothing on the error stream. This is how we read "prints exactly `one pod`". Not chosen: checking only that the output contains the text.
- **The test runs the script as a separate process,** with the same Python interpreter as pytest, the way the repo's existing script tests do. This exercises the command line the story names. Not chosen: importing `main()` and calling it directly.
- **New `scripts/` folder at the repository root,** as the story names it. The folder does not exist today.

**Assumptions**
- Checked in the code: `pytest` collects tests from `tests/`, and CI runs `pytest` on Python 3.12. If this were wrong, the new test would not run in CI.
- Checked in the code: the repo has no linter or formatter, so `pytest` is the only gate.
- Not checked: the story's "prints `one pod`" allows the trailing newline that `print` produces. If the bytes must have no newline, both the script and the test need a one-line change.
- Not checked: the plan folder `stories/ONEPOD-1/` (this summary and the plan) does not count against "No other file changes". The platform writes it, not the build.

## 5. Removed or switched off
Nothing.

## 6. Data, security and privacy
The script reads no input, stores no data, opens no network connection and needs no credentials. It adds no dependencies.

## 7. Between repositories
None. Only `roeeoz/play1` changes, and nothing else depends on the script.

## 8. Risks, and what was not tried
- Low risk: the change adds two new files and edits no existing one.
- Not tried yet: the full suite is run during the build, not during planning.

## 9. Done when
| Check | Expected |
|---|---|
| `python scripts/onepod_hello.py` | prints `one pod`, exit code 0 |
| `pytest tests/test_onepod_hello.py` | 1 passed |
| `pytest` (full suite, CI `test` job) | green |
| Files changed in the merge request (outside the plan folder) | only `scripts/onepod_hello.py` and `tests/test_onepod_hello.py`, both new |
