# Implementation log — Q7BS3-2 "QA-20261207B-AW2 truncate"

## Outcome

The only change outside the plan folder is a QA marker file,
`qa/qa-20261207b-aw2.md`, added at a person's request in a later turn (see
"Turn 2" below). There is still no change to `src/` or `tests/`.

`truncate(text: str, max_length: int, suffix: str = "...") -> str`
and its `TestTruncate` tests are already on `main` (since commit `609449c`,
found with `git log -S"def truncate" -- src`). As the approved plan decided,
nothing in `src/` or `tests/` was modified.

## What was checked

- Signature at `src/testbed_utils/textutils.py:29` matches the story exactly.
- Each `TestTruncate` test in `tests/test_textutils.py` asserts the story's
  literal value by equality or `pytest.raises` (none weakened):

| Acceptance criterion | Test | Assertion |
|---|---|---|
| `truncate("hello world", 8)` → `"hello..."` | `test_truncates_with_suffix` | `== "hello..."` |
| `truncate("hi", 10)` → `"hi"` | `test_short_text_unchanged` | `== "hi"` |
| `truncate("hello", 5)` → `"hello"` | `test_exact_fit` | `== "hello"` |
| `truncate("hello world", 2)` → `".."` | `test_tiny_limit_clips_suffix` | `== ".."` |
| negative `max_length` → `ValueError` | `test_negative_limit_raises` | `pytest.raises(ValueError)` on `truncate("x", -1)` |

## What was run (turn virtualenv, Python 3.12.15)

- `pip install -q -e ".[test]" && pytest` → `171 passed`.
- `pytest tests/test_textutils.py -k TestTruncate -v` → `5 passed, 7 deselected`.
- `git diff origin/main -- src tests` → empty.

## Departures from the plan

None. Departure from the story (recorded in the plan): the story assumes the
function is new; it was already delivered on `main`.

## Turn 2 — QA marker file (person's request)

- Request: add `qa/qa-20261207b-aw2.md` whose whole content is the single line
  `QA-20261207B-AW2 ok`; nothing else changes.
- This goes beyond the story's "no other changes" and the plan's "touch no
  other files". It was done because a person asked for it in the turn's note.
- Committed in `Q7BS3-2: add qa/qa-20261207b-aw2.md`. The file is the one line
  plus a trailing newline, the same as the existing `qa/qa-20261207b-s1.md`.
- Because a file outside the plan folder changed, this story now opens a merge
  request.
- Re-ran `pip install -q -e ".[test]" && pytest` → `171 passed`. `CI_FAIL` is
  absent at the repository root. `git diff origin/main --stat` shows only the
  new qa file and the plan folder.

## Not verified here

The GitHub CI run on the merge request; its result at the head commit is the record.
