# PLAY-207 — QA-20261218-S2 reverse_words() in qa/

## Context
Story PLAY-207 asks for a standalone `reverse_words(text)` helper in `qa/` that
returns the words of `text` in reverse order, plus a unit test beside it.
Acceptance: `reverse_words('a b c') == 'c b a'`; change no other file.

## Files (new only)
1. `qa/qa_20261218_s2_reverse.py`
2. `qa/test_qa_20261218_s2_reverse.py`

No change to `pyproject.toml`, `tests/`, `src/`, README or CI ("change no other file").
The platform itself writes `stories/PLAY-207/plan.md` and `implementation-log.md`
(the story's plan folder) on the work branch. That is the platform's convention
and not part of the code change; the build does not write anything else there.

## Implementation
`qa/qa_20261218_s2_reverse.py`:
```python
"""QA-20261218-S2: reverse the order of words in a string."""


def reverse_words(text: str) -> str:
    """Return the words of *text* in reverse order, joined by single spaces.

    >>> reverse_words("a b c")
    'c b a'
    """
    return " ".join(reversed(text.split()))
```
The story does not say how whitespace is handled, so this is a design choice:
words are whitespace-separated (`str.split()`), runs of whitespace collapse to
one space, and empty input returns `""`. Uses only the standard library.
The existing `testbed_utils.textutils.reverse_text` (`src/testbed_utils/textutils.py:69`)
is `return text[::-1]`. It reverses characters rather than words, so the helper
does not use it.

`qa/test_qa_20261218_s2_reverse.py`: plain pytest functions with
`from qa_20261218_s2_reverse import reverse_words`.
- Required: `reverse_words("a b c") == "c b a"` (the acceptance criterion).
- Optional cases that pin down the whitespace choice above: a single word
  `"hello"` → `"hello"`, and empty `""` → `""`.

The bare import works under pytest's default `prepend` import mode. These
conditions were checked in the repo:
- `qa/` has no `__init__.py`.
- There is no `conftest.py`, and no `pytest.ini`, `setup.cfg` or `tox.ini`.
- `pyproject.toml`'s `addopts` is just `"-q"`, so it sets no `--import-mode`.
- No other module is named `qa_20261218_s2_reverse`.

## Known limitation (departure-adjacent, for the approving developer)
`pyproject.toml` has `testpaths = ["tests"]`, and `.github/workflows/ci.yml`
runs bare `pytest`. Both were checked. So **CI will not collect the new test**.
Adding `qa` to `testpaths` would change another file and break "change no other
file", so the plan leaves `pyproject.toml` alone. The test runs only when called
explicitly (see below). The approving developer accepts this.

## Verification
Run these from the repo root after `pip install -q -e ".[test]"`:
1. `pytest qa/test_qa_20261218_s2_reverse.py`: all tests pass.
2. `pytest`: the existing gate still passes.
3. `git diff --name-only main...HEAD -- . ':!stories/PLAY-207'` lists exactly
   `qa/qa_20261218_s2_reverse.py` and `qa/test_qa_20261218_s2_reverse.py`.
