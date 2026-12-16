# Plan: add a `kebab_case` helper (story 7ffe7653)

## Context
The story asks for one new text helper, `kebab_case(text)`, appended at the very
end of `src/testbed_utils/textutils.py` (after `whisper`), plus one small test at
the very end of `tests/test_textutils.py`. It lower-cases the text and joins its
whitespace-separated words with hyphens. The story says "Nothing else", so the
code change is limited to these two files, each changed only at its end.

## Changes

### 1. `src/testbed_utils/textutils.py`: append after `whisper` (end of file)
Use the same shape as `whisper`, the last helper in the file: type hints and a
one-line docstring with no `>>>` example, so the story's single test stays the
only test.

```python


def kebab_case(text: str) -> str:
    """Return *text* lower-cased with its whitespace-separated words joined by hyphens."""
    return "-".join(text.lower().split())
```

`str.split()` with no argument splits on any run of whitespace and drops
leading and trailing whitespace. `word_count` in the same file uses the same
rule. So `"  Hello   World "` gives `"hello-world"` and `""` gives `""`.
Punctuation is left as it is. That is the difference from `slugify`, which the
story didn't ask to reuse.

### 2. `tests/test_textutils.py`: append at end of file (after `TestWhisper`)
```python


class TestKebabCase:
    def test_lowercases_and_hyphenates_words(self):
        from testbed_utils.textutils import kebab_case

        assert kebab_case("  Hello   Big WORLD ") == "hello-big-world"
```

The import goes inside the test so the whole change stays at the very end of the
file, as the story asks. The file already does this:
`TestTruncate.test_negative_limit_raises` runs `import pytest` inside the test.

## Out of scope
Two things are not touched, by the story's "Nothing else":
- `src/testbed_utils/__init__.py` and its `__all__`. `kebab_case` is not
  re-exported from the package.
- The top-level import line of `tests/test_textutils.py`.

## Verification
From the repo root (`/workspace/play1-79db628f23`), per `.factory/testing.md`:
```
pip install -q -e ".[test]" && pytest
```
The whole suite must pass, including the new
`TestKebabCase::test_lowercases_and_hyphenates_words`. `pyproject.toml` sets
pytest's `addopts = "-q"` with no `--doctest-modules`.

Scope check: the code commit's `git show --stat` must list exactly
`src/testbed_utils/textutils.py` and `tests/test_textutils.py`, and both diffs
must only add lines at the end of the file. The platform's workflow also keeps
the story's documents in its plan folder `stories/7ffe7653/` (`plan.md`, and the
build's `implementation-log.md`). They are committed separately and are not
code changes.
