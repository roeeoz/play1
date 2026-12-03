# PLAY3-19 — implementation log

## What was done

Built as planned, two new files and nothing else:

- `qa/qa-20261203-s1.sh` (mode 100755): prints its first argument upper-cased
  (`printf '%s\n' "$1" | tr '[:lower:]' '[:upper:]'`); with no argument
  (`$# == 0`) prints `USAGE: qa-20261203-s1.sh <text>` on stdout and exits 2.
- `tests/test_qa_20261203_s1.py`: pytest module in the repo's existing style
  for qa scripts (cf. `tests/test_qa_20261109_s1_a.py`) — upper-casing cases,
  first-argument-only, literal `-n` and backslash, empty argument, run from
  another directory, the no-argument usage/exit 2, and script shape
  (shebang, executable bit, LF endings).

The test file is the one addition beyond the script, which the story allows
when the repo has a test convention (it does: pytest tests for `qa/` scripts,
and `.factory/testing.md` names `pytest` as the gate).

## Choices left open by the story (as in the plan)

- Usage line goes to stdout (story says "prints" and names no stream).
- `""` counts as an argument: prints an empty line, exit 0.
- `tr` instead of `${1^^}` so it works on bash 3.2 (macOS). Upper-casing is
  guaranteed for ASCII letters only; non-ASCII may pass through unchanged
  depending on platform/locale. Tests cover ASCII only.

No departures from the plan.

## Verification

- `pip install -q -e ".[test]" && pytest` in the turn's virtualenv
  (Python 3.14.6; CI uses 3.12): whole suite passed (171 tests), the new
  module 12 passed.
- Manual: `qa/qa-20261203-s1.sh 'hello world'` → `HELLO WORLD`;
  `qa/qa-20261203-s1.sh` → usage line, exit code 2. Ran (and the
  tests ran) under `/bin/bash` 3.2.57 (macOS), so the bash-3.2 path is
  checked; CI's bash 5 on Ubuntu is covered by the CI run.
- `shellcheck qa/qa-20261203-s1.sh`: no findings.
- `git diff --stat main...HEAD` shows only the two new files besides the
  platform's plan commits (`stories/PLAY3-19/plan.md`, `approval.json`).
