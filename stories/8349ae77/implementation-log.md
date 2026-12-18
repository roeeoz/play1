# Implementation log: QA-20261218-P2, `count_vowels()` in `qa/`

## What changed
- New file `qa/qa_20261218_p2_vowels.py` (commit `QA-20261218-P2: add count_vowels() in qa/ with test`):
  `count_vowels(text: str) -> int` counts a, e, i, o, u case-insensitively. It holds exactly one test,
  `test_count_vowels` (`"AEIOU and xyz"` → 6), in the same module, because the story names one file and
  allows no other change.
- No other file outside the plan folder changed. The build followed the plan as written, with no departures.

## What ran (Python 3 in the turn's virtualenv, after `pip install -q -e ".[test]"`)
- `pytest qa/qa_20261218_p2_vowels.py`: 1 passed.
- `pytest` (the repository's gate, `testpaths = ["tests"]`): 178 passed.
- Manual spot check: `""` → 0, `"Hello World"` → 3, `"rhythm"` → 0, `"ÉA"` → 1. Only the five plain
  letters count, as the docstring says.
- `git diff --name-only main...HEAD -- . ':!stories/8349ae77'` lists only `qa/qa_20261218_p2_vowels.py`.
  The plan folder holds `plan.md` and `approval.json` from the platform, plus this log.
- No linter or formatter is configured in the repository (`.factory/testing.md`), so none ran.

## Open points for the reviewer
- **CI does not collect the new test.** `pyproject.toml` sets `testpaths = ["tests"]`, and CI runs a plain
  `pytest`. The test runs only when the file is passed to pytest by hand. Fixing that would mean changing a
  second file, which the story forbids.
- **Layout gate conflict.** Rule 1 of the repo gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`)
  says Python source goes under `src/` and tests under `tests/`. A file in `qa/` breaks that rule, as PLAY-207's
  `qa/` files did. The path is kept because the story names it. Moving the code would change the story's scope,
  and that is the developer's decision.

## Check round 1: findings and what was done

- **F-bcfec605 (fixed).** `count_vowels("İSTANBUL")` returned 3: `"İ".lower()` is `"i"` plus a combining dot,
  and the old code lowercased the whole string before it counted. The code now lowercases one character at a
  time (`sum(1 for ch in text if ch.lower() in VOWELS)`), so the two-character result is no longer counted as
  a vowel. `test_count_vowels` gained a second assertion, `count_vowels("İSTANBUL") == 2`. The file still
  holds one test. With the old expression the input gives 3, so the new assertion would catch a regression.
  After the fix, `pytest qa/qa_20261218_p2_vowels.py` reports 1 passed and the full `pytest` reports 178 passed.
- **PLAY-G1 (left open: the developer decides).** The repo gate's rule 1 wants source under `src/` and tests
  under `tests/`. Passing it means moving the code out of `qa/qa_20261218_p2_vowels.py` (the path the story
  names) and adding files elsewhere, which breaks the story's "Change no other file." The plan raised this
  conflict for the developer before the build. Resolving it changes what was asked and approved, so this build
  cannot make that change. If the developer widens the scope, the fix is: `count_vowels()` goes into a module
  under `src/testbed_utils/` and its test into `tests/`, where CI's `pytest` (`testpaths = ["tests"]`) would
  also collect it.

## Check round 2

- **PLAY-G1 (still open: the developer decides).** The finding hasn't changed, and I didn't change the code for
  it this round. The reason is the one given in round 1: the gate's fix moves the code out of the path the story
  names and changes other files, which "Change no other file" forbids. The gate's finding says the same, that
  the developer has to widen the story's scope first. The check wasn't suppressed or weakened. Nothing else is
  open.
