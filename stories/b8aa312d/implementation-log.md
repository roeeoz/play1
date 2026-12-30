## Summary

- play1: new `shout(text)` in `src/testbed_utils/qa_s5.py` returns the text in upper case with one `!` appended. The `!` is always added, so `shout("hi!") == "HI!!"`. Tests are in `tests/test_qa_s5.py`, including a case with digits (`shout("abc123") == "ABC123!"`).
- qa-20261203-untrusted: new exported `labelMajor(version)` in `src/label.js` returns `v<major>` for a valid semantic version. On anything else it throws the same error as `label` (`not a semantic version: …`). Tests are in `test/label.test.js`.
- qa-20261203-untrusted: `.factory/testing.md` now declares the unit tests (`npm test`) as the `unit` layer, so the factory's test gate runs them on the merge request. The developer asked for this in the story chat.
- Nothing else changes in either repository.

## Build — 2026-12-30

### What changed
- **roeeoz/play1**
  - Added `src/testbed_utils/qa_s5.py` with `shout(text) -> str` (`text.upper() + "!"`). It is written inline, not as a wrapper around `textutils.shout`, and is not exported from `testbed_utils/__init__.py`.
  - Added `tests/test_qa_s5.py` with 4 cases: a plain word, mixed case with spaces, the empty string, and input that already ends in `!`.
- **roeeoz/qa-20261203-untrusted**
  - `src/label.js` gains `labelMajor(version)`. It uses the same strict `semver.parse` check and the same error as `label`. `label` is unchanged.
  - `test/label.test.js` gains 3 tests: majors `1.4.2` → `v1` and `12.0.0` → `v12`, prerelease `2.0.0-rc.1` → `v2`, and `banana` and `1.2` both throw.

### What was run
- play1: `pip install -e ".[test]"` in the turn's virtualenv, then `pytest tests/test_qa_s5.py` → 4 passed. `python -m doctest src/testbed_utils/qa_s5.py` → passed.
- qa-untrusted: `npm install && npm test` → 5 tests, 5 passed (2 existing, 3 new).

### Not verified / departures from the plan
- The plan's verification also runs play1's full `pytest`. Full suites are not part of the build step, so it was not run here; the later test and CI steps run it. The plan notes that `tests/test_qa_project_secret.py` fails without the project secret in the environment, and that failure has nothing to do with this change.
- The plan's verification also runs qa-untrusted's `npm test`. It is that repository's whole test command and covers only `test/label.test.js`, so it was run.
- No other departures from the plan.

## Follow-up — 2026-12-30: digits test case

The developer asked for this in the story chat.

### What changed
- **roeeoz/play1**: `tests/test_qa_s5.py` gains `test_digits_are_kept`, which checks that `shout("abc123") == "ABC123!"`.
- **roeeoz/qa-20261203-untrusted**: nothing, as the developer asked.

### What was run
- play1: `pytest tests/test_qa_s5.py` → 5 passed.

### Not verified / departures from the plan
- The approved plan lists 4 test cases. This fifth one comes from the developer's request in the story chat. There are no other departures.

## Follow-up — 2026-12-30: test declaration in qa-20261203-untrusted

The developer asked for this in the story chat.

### What changed
- **roeeoz/qa-20261203-untrusted**: new `.factory/testing.md`. It describes the repository's only suite (`node:test` in `test/`), says how to run all of it or one file, and says where it runs: the factory's test gate and GitHub Actions CI. It declares one layer, `unit` (`npm test`, `runBy: local`, default 600 s time limit).
- **roeeoz/play1**: only this log.

### What was run
- Nothing. The factory's checks run the declared `unit` layer after the session.

### Departures from the plan
- The plan and the story ("Nothing else") do not include the declaration file. It was added because the developer asked for it in the story chat.
