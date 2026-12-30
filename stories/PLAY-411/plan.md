# PLAY-411 — QA-20261230-S3 C: is it a long text

## Context
Story PLAY-411 asks for `is_long(text: str) -> bool` in a new file `src/testbed_utils/qa_s3c.py`. It returns
`True` when `count_words(text)` from `testbed_utils.qa_s3d` is more than 100. The tests go in `tests/test_qa_s3c.py`.
The story has no epic and no web links.

The story is **blocked by PLAY-410** ("D: count words", status *Idea*, not Done). PLAY-410 adds
`count_words(text: str) -> int` in `src/testbed_utils/qa_s3d.py`. That file isn't on `main`, on this branch
(`halo/feat/play-411-20261230-065118`) or on any remote branch. The ticket gives PLAY-410 no counting rule.

## The change — repository `play1-79db628f23`
- **Create `src/testbed_utils/qa_s3c.py`** in the style of `qa_s3b.py`: a module docstring,
  `from __future__ import annotations`, and `from testbed_utils.textutils import word_count`, then
  `def is_long(text: str) -> bool: return word_count(text) > 100`.
  The docstring has doctests: `is_long("short text")` gives `False`, and `is_long("word " * 101)` gives `True`.
  A one-line comment beside the import names PLAY-410 and says to switch to `qa_s3d.count_words`.
- **Create `tests/test_qa_s3c.py`** in the style of `tests/test_qa_s3b.py`.

## Decisions
- **The workaround for the open blocker:** `is_long` counts with the existing `textutils.word_count`
  (`len(text.split())`), not `qa_s3d.count_words`. This story doesn't create `qa_s3d.py`. If it did, it would do
  PLAY-410's work and the two merge requests would both add the same file and conflict.
- "More than 100" is strict: 100 words gives `False` and 101 gives `True`. This follows the ticket's wording.
- `is_long` is not exported from `testbed_utils/__init__.py`, the same as `qa_s3`/`qa_s3b`.

## Tests (`tests/test_qa_s3c.py`)
- Exactly 100 words gives `False`. 101 words gives `True`. `""` gives `False`.
- The test texts use only single-space-separated plain words, so a whitespace-based `count_words` should give
  the same counts. PLAY-410 has no counting rule yet, so check this when you switch.
- `doctest.testmod(qa_s3c)` passes. The story didn't ask for this; it follows `tests/test_qa_s3b.py`.
- The repository's gate (`pytest`, see `.factory/testing.md`) runs them.

## Unfinished dependencies
*(Copy this section into the merge request's description.)*
- **PLAY-410 — "D: count words" (status: Idea, not Done).**
  - *Workaround:* `qa_s3c.is_long` counts words with `testbed_utils.textutils.word_count`
    (whitespace split) because `testbed_utils.qa_s3d.count_words` doesn't exist yet.
  - *What's left once PLAY-410 is Done:* in `src/testbed_utils/qa_s3c.py`, change the import to
    `from testbed_utils.qa_s3d import count_words`, call it in `is_long`, and remove the PLAY-410 comment. Then
    re-run `pytest`. If PLAY-410 counts words differently from a whitespace split, review the tests' boundary inputs.
  - *Until then:* PLAY-411 doesn't fully meet its own text. The switch is recorded only here, in the merge request
    and in the code comment. Nothing in Jira tracks it yet.

## Where this departs from the story
- It uses `textutils.word_count` instead of `qa_s3d.count_words` because PLAY-410 isn't done (see above).

## Left out
- `qa_s3d.py` / `count_words` (that's PLAY-410), changes to `textutils`, a CLI and a package export.
