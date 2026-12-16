# Plan: add a `snake_case` helper (story a5a59d7c)

## Context
The story asks for one new text helper, `snake_case(text)`, at the very end of
`src/testbed_utils/textutils.py`, after `whisper`. It lower-cases the text and joins the
words with underscores. The story also asks for one small test at the very end of
`tests/test_textutils.py`, and says "Nothing else."

Repo: `play1-79db628f23` (roeeoz/play1), branch `halo/feat/a5a59d7c-20261216-123230`,
target `main`. The code base is at `56960d9`. The only commit on the branch since then
(`80e5f7f`) adds this plan. The repo has no CLAUDE.md or AGENTS.md. `.factory/testing.md`
names the gate: `pip install -e ".[test]" && pytest`.

**Departures from the story, asked for by the developer:**
- `snake_case` also treats **hyphens** and **dots** as word separators. The story itself
  mentions only whitespace-separated words. With this change, `"big-World.now"` becomes
  `big_world_now`.
- The test class is named **`TestSnakeCaseHelper`**.

## Changes

### 1. `src/testbed_utils/textutils.py`: append at the very end, after `whisper`
`whisper` is currently the last function in the file. The new function goes at the end of
the file, with two blank lines before the `def`. It has a plain one-line docstring, like
`whisper`, and no doctest.

```python
def snake_case(text: str) -> str:
    """Return *text* lower-cased with its words (split on whitespace, hyphens and dots) joined by underscores."""
    return "_".join(text.lower().replace("-", " ").replace(".", " ").split())
```

- Each hyphen and dot becomes a space. Then `str.split()` with no arguments does the
  splitting, the same split `word_count` uses. A run of any mix of whitespace, hyphens and
  dots counts as one separator, and separators at either end are dropped. For example,
  `"a - b"` becomes `a_b`, `"x..y"` becomes `x_y` and `".x-"` becomes `x`.
- It changes nothing else: other punctuation and existing underscores stay as they are. It
  needs no new import.

### 2. `tests/test_textutils.py`: append at the very end of the file
`class TestWhisper` is currently the last block in the file. Add the following after it, at
the end of the file:

```python


class TestSnakeCaseHelper:
    def test_lowercases_and_joins_words(self):
        from testbed_utils.textutils import snake_case

        assert snake_case("Hello  Big-World.Now") == "hello_big_world_now"
```

- The one test checks lower-casing, a run of whitespace, a hyphen and a dot together.
- The import sits inside the test so the whole change stays at the end of the file. The
  file already imports this way: `import pytest` sits inside
  `TestTruncate.test_negative_limit_raises`. Line 1's import is left unchanged.

No other files change: no README, no `__init__` export, no CLI. The repo's pytest config
(`addopts = "-q"`) does not collect doctests, and no existing test runs doctests on
`textutils`.

## Verification
From the repo root:
```
pip install -q -e ".[test]" && pytest
```
The whole suite must pass, including `TestSnakeCaseHelper`. A quick extra check is
`python -c "from testbed_utils.textutils import snake_case; print(snake_case('  Foo BAR-baz.qux '))"`,
which should print `foo_bar_baz_qux`.
