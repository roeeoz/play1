# Plan: Q7BS3-1, count words in a text

## Context

The story asks for `word_count(text: str) -> int` in `testbed_utils.textutils`.
It returns the number of whitespace-separated words. The story also asks for a
unit test in `tests/test_textutils.py` for each of its three cases.

**Story key.** The platform assigned this story the tracker key `Q7BS3-1`.
The work branch `halo/feat/q7bs3-1-20261207-192835` and the plan folder
`stories/Q7BS3-1/` both use that key. `QA-20261207B-S3` is only the label at
the start of the story's title, not a ticket key. All paths below therefore use
`Q7BS3-1`.

**Finding: the target branch `main` already does all of this.** It has done so
since the scaffold commit `609449c`. I checked it twice during planning by
reading the files themselves, not a summary. On the second check the work
branch head and `origin/main` were the same commit, `3cb85f9`, and the work
branch had no changes to `src/` or `tests/`:

- `src/testbed_utils/textutils.py:46` defines `word_count(text: str) -> int`
  and returns `len(text.split())`. Called with no arguments, `str.split()`
  splits on runs of whitespace and drops leading and trailing whitespace, so it
  behaves exactly as the story asks.
- `src/testbed_utils/__init__.py` re-exports it: `"word_count"` is in `__all__`.
- In `tests/test_textutils.py`, the class `TestWordCount` covers every case:
  - `test_basic`: `assert word_count("the quick brown fox") == 4` (AC1)
  - `test_extra_whitespace`: `assert word_count("  a   b  ") == 2` (AC2)
  - `test_empty`: `assert word_count("") == 0` (AC3)
  - So AC4 (a unit test for each case) is met too.

The planning sandbox has neither pytest nor pypdf installed, so I could not run
the tests there. The build runs them (step 2). The build's results are the
proof; the claims above are not.

## Decision (auto mode, conservative)

**This is a departure from the story: if the build confirms the finding, it
changes no source or test code.** Rewriting or re-adding the function or its
tests would duplicate working code or churn it, and the story says "nothing
beyond this". The deliverable is therefore a verification, not new code.
Reviewers should read the merge request as "already met on `main`, verified".

The only file the build commits is `stories/Q7BS3-1/implementation-log.md`.
The platform's own process defines that file as "the log the build keeps" in
the story's plan folder, and earlier stories' folders such as
`stories/PLAY3-19/` hold one too. It is a process record, not product code, so
it does not add to the product scope the story limits ("no CLI, no other
functions").

Left out on purpose:
- No extra test cases, such as tabs or newlines, because they are outside the ACs.
- No CLI, no other functions, no duplicate test file.

## Build steps

1. On `halo/feat/q7bs3-1-20261207-192835` in `/workspace/play1-79db628f23`,
   check that `word_count` and the three `TestWordCount` asserts match the
   Context above.
   **Fallback:** if `word_count` or any of the three tests is missing or
   different, add or fix only what is missing:
   - the function goes in `src/testbed_utils/textutils.py`, as `len(text.split())`;
   - the tests go in the `TestWordCount` class of `tests/test_textutils.py`.

   Add no docstring and no doctest: the story asks for neither. If the
   function has to be added, also export it from
   `src/testbed_utils/__init__.py`, the way the package's other helpers are
   exported.
2. Run the tests:
   - **AC proof:** `pytest tests/test_textutils.py -k WordCount -v`, which
     should show 3 passed.
   - **Repo gate:** `pip install -q -e ".[test]" && pytest`. The repo's
     `.factory/testing.md` names this as its required pre-merge check, and CI
     runs the same command on the merge request.

   If the packages cannot be installed (for example, no package index is
   reachable), say so in the log and leave CI's run of the merge request as the
   proof. Do not change code to work around it. If a test unrelated to
   `word_count` fails, record it in the log and do not fix it here, because
   that is outside this story.
3. Write `stories/Q7BS3-1/implementation-log.md` with:
   - whether step 1 found the ACs already met (commit `609449c`) or used the fallback;
   - the mapping from each AC to its test;
   - the pytest output.

## Verification

- `pytest tests/test_textutils.py -k WordCount -v` shows the 3 `TestWordCount`
  tests passing.
- The full `pytest` run is green. The repo has no linter or formatter, per
  `.factory/testing.md`.
- `git diff main...HEAD` touches only `stories/Q7BS3-1/`, plus
  `src/testbed_utils/textutils.py` and `tests/test_textutils.py` only if the
  step 1 fallback was used.
