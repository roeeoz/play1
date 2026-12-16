# Plan — Q7BS3-2 "QA-20261207B-AW2 truncate"

`Q7BS3-2` is this story's tracker key and `QA-20261207B-AW2 truncate` is its
title. Both refer to the same item. The platform assigned the key, the plan
folder `stories/Q7BS3-2/` and the work branch `halo/feat/q7bs3-2-20261208-004231`.

## Context

The story asks for `truncate(text: str, max_length: int, suffix: str = "...") -> str`
in `src/testbed_utils/textutils.py`, with unit tests in `tests/test_textutils.py`
(class `TestTruncate`).

**Finding: this is already fully implemented on the target branch `main`.**
The work branch was cut from `main` at `0556446`, so it has the same code. The
function and tests have existed since the repo's first commit, `609449c`
(`git log -S"def truncate"`). The planner read the code as follows.

`src/testbed_utils/textutils.py:29` has the story's exact signature:

```python
def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(text) <= max_length:
        return text
    if max_length <= len(suffix):
        return suffix[:max_length]
    return text[: max_length - len(suffix)] + suffix
```

`tests/test_textutils.py:17`, `class TestTruncate`, asserts each of the story's
literal values exactly. Every check is an equality check or `pytest.raises`;
none is weaker, such as a length-only check.

| Acceptance criterion | Test | Assertion in the file |
|---|---|---|
| `truncate("hello world", 8)` → `"hello..."` | `test_truncates_with_suffix` | `assert truncate("hello world", 8) == "hello..."` |
| `truncate("hi", 10)` → `"hi"` | `test_short_text_unchanged` | `assert truncate("hi", 10) == "hi"` |
| `truncate("hello", 5)` → `"hello"` | `test_exact_fit` | `assert truncate("hello", 5) == "hello"` |
| `truncate("hello world", 2)` → `".."` | `test_tiny_limit_clips_suffix` | `assert truncate("hello world", 2) == ".."` |
| negative `max_length` → `ValueError` | `test_negative_limit_raises` | `with pytest.raises(ValueError): truncate("x", -1)` |

## Decision (auto mode)

**Make no change in `src/` or `tests/`.** Every acceptance criterion is already
met. The story says "Nothing beyond this: no other changes". Rewriting the
function or the tests would change no behaviour and could add a duplicate
`TestTruncate` class. This is the most conservative choice and the easiest to
undo.

**Departure from the story:** the story assumes the function does not exist
yet. Here it is delivered by code that is already on `main`, not by a new
change.

**What the plan folder is:** `stories/Q7BS3-2/` is the factory's process
scaffolding, not a product change. The platform writes `plan.md` there, and
the build keeps `implementation-log.md` there as its required record. Neither
file counts against the story's "no other changes", and neither opens a merge
request.

**How the story is closed:** no code change means no merge request opens. The
platform still moves `Q7BS3-2` through its statuses and comments on it with a
link to the factory record. That record is where the outcome and the evidence
are: the implementation log with the mapping above and the test output. A
person reading that record accepts the story as closed with no code change.
Accepting this plan means closing the story without a code change.

## Build steps

1. Do not modify `src/` or `tests/`.
2. **Check the assertions, not just the results.** Re-read each of the five
   `TestTruncate` tests and confirm it still asserts exactly the value in the
   table above: `"hello..."`, `"hi"`, `"hello"`, `".."`, `ValueError`. Confirm
   the signature in `textutils.py` matches the story's.
3. Run the repo's gate from `.factory/testing.md` at the repo root:
   `pip install -q -e ".[test]" && pytest`. Also run
   `pytest tests/test_textutils.py -k TestTruncate -v`. All tests must pass,
   including the 5 `TestTruncate` tests.
4. Confirm `git diff origin/main -- src tests` is empty.
5. Write `stories/Q7BS3-2/implementation-log.md`. Record:
   - the criterion → test → assertion table;
   - the commit where `truncate` came from (`609449c`);
   - the test output;
   - that no code change was needed, so no merge request opens.

**Fallback, if step 2 or step 3 fails:** make the smallest fix to `truncate`,
or to the matching `TestTruncate` test, and record it in the log. Change a test
only to make it assert the story's literal values. Never weaken a test or
change it to fit what the current code does. Touch no other files.

## Verification

- `pytest` passes in full, and `TestTruncate` has 5 passing tests whose
  assertions match the story's values exactly.
- Nothing differs from `main` outside `stories/Q7BS3-2/`.
