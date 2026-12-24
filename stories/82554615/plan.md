# Plan — truncate_middle (story 82554615)

## Context
The story asks for one new text helper, `truncate_middle(text, width)`, in
`src/testbed_utils/textutils.py`. When the text is longer than `width`, it keeps the start and the end and puts "…" in the middle, so the result is exactly `width` characters. Unit tests must cover a width below 3, an odd width and an even width. The story ends with "Nothing else."

## The change — repo `play1`

1. **`src/testbed_utils/textutils.py`**: add `truncate_middle` after `truncate`, with a docstring and a doctest example in the style of the module's other functions.
2. **`tests/test_textutils.py`**: import `truncate_middle` and add a `TestTruncateMiddle` class after `TestTruncate`.

## Decisions (the story left these open)

- **Signature:** `truncate_middle(text: str, width: int) -> str`.
- **Marker:** the single character `"…"` (U+2026), as the story writes it, not `"..."`. It counts as 1 character toward `width`.
- **Text that fits** (`len(text) <= width`): return it unchanged, like `truncate`.
- **Split:** `keep = width - 1`, `head = (keep + 1) // 2`, `tail = keep // 2`, and the result is `text[:head] + "…" + text[len(text) - tail:]`. When `keep` is odd, the start keeps the extra character. Write the tail slice as `text[len(text)-tail:]`, not `text[-tail:]`, because `text[-0:]` would return the whole string.
  - Example, `"abcdefghij"`: width 5 gives `"ab…ij"`; width 6 gives `"abc…ij"`.
- **Width below 3:** the result is still exactly `width` long.
  - Width 0 needs its own branch that returns `""`. The split formula does not cover it: at width 0, `keep = -1`, and Python's floor division makes `tail = -1 // 2 = -1`, so the formula would return `"…"`. Put this branch after the "text fits" check.
  - Widths 1 and 2 use the formula: width 1 gives `"…"` and width 2 gives `"a…"`.
- **Negative width:** raise `ValueError("width must be non-negative")`, checked first. This matches `truncate` in the same module, which raises `ValueError("max_length must be non-negative")`. Without the check, the formula returns a broken string instead of failing. The story does not ask for this; see Departures.

## Tests (`tests/test_textutils.py::TestTruncateMiddle`)
- Text shorter than `width` and text exactly `width` long are both returned unchanged.
- Odd width: `truncate_middle("abcdefghij", 5) == "ab…ij"`.
- Even width: `truncate_middle("abcdefghij", 6) == "abc…ij"`.
- Width below 3: width 2 gives `"a…"`, width 1 gives `"…"`, width 0 gives `""`.
- For every width from 0 to 9 on a 10-character text, the result length equals `width`.
- A negative width raises `ValueError`.

## Left out (because of "Nothing else")
- No export from `testbed_utils/__init__.py` and no change to `__all__` (the README's canned task B asked for an export, but this story does not).
- No README or docs change, and no `marker` or `suffix` parameter.

## Departures from the story
- **Added:** a negative width raises `ValueError`, with one test. This is not in the story ("Nothing else"). It is kept for consistency with `truncate` and because the formula would otherwise return a broken string. If the developer declines it, drop the check and its test.
- **Choice where the story is silent:** width below 3 returns a short result (`"a…"`, `"…"`, `""`) instead of raising.

## Verification
From the repo root, per `.factory/testing.md`: `pip install -e ".[test]"`, then `pytest`. The whole suite must pass, including the new `TestTruncateMiddle` tests. Pytest here does not run doctests (`addopts = "-q"`, no `--doctest-modules`), so the docstring example is documentation only. Keep it correct anyway.
