# Plan: add a `kebab_case` helper (story 7ffe7653)

## Context
The story asks for one new text helper, `kebab_case(text)`, appended at the very
end of `src/testbed_utils/textutils.py` (after `whisper`), plus one small test at
the very end of `tests/test_textutils.py`. It lower-cases the text and joins its
whitespace-separated words with hyphens. The story says "Nothing else", so the
code change is limited to these two files, each changed only at its end.

**Addition beyond the story, at the developer's request:** underscores and
hyphens in the input also count as word separators, so
`kebab_case("Hello_big-World")` gives `"hello-big-world"`. It stays one small
function and one test.

## Changes

### 1. `src/testbed_utils/textutils.py`: append after `whisper` (end of file)
Give it type hints and a short docstring, like `whisper`, the last helper in the
file. The docstring is two sentences, because the separator rule needs saying.
It must have **no `>>>` example**, so the story's one test stays the only test.
(Checked in the code: `whisper` has no doctest. `pyproject.toml` sets pytest's
`addopts = "-q"` with no `--doctest-modules`, so doctests are not collected
today either. Leaving the example out keeps it that way.)

```python


def kebab_case(text: str) -> str:
    """Return *text* lower-cased with its words joined by hyphens.

    Whitespace, underscores and hyphens all separate words.
    """
    return "-".join(text.lower().replace("_", " ").replace("-", " ").split())
```

Underscores and hyphens are first turned into spaces. Then `str.split()` with
no argument splits on any run of whitespace and drops anything at either end.
This follows from the story's "whitespace-separated words" and the developer's
ruling. (`word_count` in the same file also uses `text.split()`, checked in the
code.) So runs of mixed separators
collapse to one hyphen, and separators at the start or end disappear:
`"  Hello__big--World "` gives `"hello-big-world"`, `"-a-"` gives `"a"`, and
`""` gives `""`. Other punctuation is left as it is, which is the difference
from `slugify`. No regex is needed, so the module's `re` constants are not
touched.

### 2. `tests/test_textutils.py`: append at end of file (after `TestWhisper`)
```python


class TestKebabCase:
    def test_lowercases_and_hyphenates_words(self):
        from testbed_utils.textutils import kebab_case

        assert kebab_case("Hello_big-World") == "hello-big-world"
        assert kebab_case("  Hello   Big WORLD ") == "hello-big-world"
```

This is one test. Its first assert is the developer's example (underscore and
hyphen separators). Its second covers the story's own rule: lower-casing, runs
of whitespace, and whitespace at either end.

The import goes inside the test so the whole change stays at the very end of the
file, as the story asks. The file already does this (checked in the code):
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
`TestKebabCase::test_lowercases_and_hyphenates_words`.

Scope check: the code commit's `git show --stat` must list exactly
`src/testbed_utils/textutils.py` and `tests/test_textutils.py`, and both diffs
must only add lines at the end of the file. The build commits nothing else to
the repository.

## Platform requirement (outside the story's scope)
The factory platform keeps the story's own documents in the plan folder
`stories/7ffe7653/` on the work branch. These are `plan.md`, which the platform
already wrote from this plan in commit `7810994`, and `implementation-log.md`,
which the factory's build stage requires the build to keep. This comes from the
platform's process, not from the repository or the story. It is the same pattern
earlier stories followed, for example `stories/SBX-4/` in commit `56960d9`.
These files are not part of the story's code change.
