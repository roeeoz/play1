## Summary

- `play1`: added `is_palindrome(value: str) -> bool` to `src/testbed_utils/textutils.py`. It ignores case (`kept.casefold() == kept[::-1].casefold()`: the string is reversed before folding, so letters that fold to several code points such as `İ` still work), keeps only letters and digits (`isalpha() or isdigit()`), and returns True for the empty string. Added one test, `TestIsPalindrome.test_basic`, to `tests/test_textutils.py`.
- Departure from the plan (review finding F-6e25e102): the plan folded the joined string and then reversed it. That made `is_palindrome("İ")` return False, because `İ` folds to `i` plus a combining dot and the reversal reversed those two code points too. The function now reverses first and then folds both sides. `"ssß"` still works.
- Departure from the story, approved in the plan: the parameter is named `value`, not `text`, as the developer asked. Callers passing it by keyword must use `value=`.
- Verified locally: `pip install -e ".[test]" && pytest` passed 128 tests on Python 3.12 (also after the review fix). The CI `test` job at the head commit is the authoritative result.

## Log

- Built what the plan says, with no departures from it. One cosmetic change: the test file's import line is now wrapped in parentheses, because adding `is_palindrome` would have made the single line too long.
- Ran these in the turn's virtualenv:
  - `pip install -e ".[test]"`, then `pytest`: 128 passed.
  - `doctest.testmod(textutils)` by hand: 5 attempted, 0 failed. It confirms the new docstring example. As the plan says, no doctest run was added to the suite.
  - Edge checks by hand: `"!!"` returns True, `"ssß"` returns True (casefold), `"Ab½a"` returns True (`½` is dropped), and `"ab"` returns False.
- Removed install leftovers (`__pycache__`, `*.egg-info`, `.pytest_cache`) from the checkout.
- Nothing left unverified, apart from CI itself, which runs on the merge request.

## Turn 2 — review fix

- Finding F-6e25e102 is correct. `casefold()` can turn one letter into several code points (`İ` becomes `i` + U+0307, and `ŉ` becomes `ʼn`), and `folded[::-1]` reversed them, so `is_palindrome("İ")` returned False. I replaced the comparison with `kept.casefold() == kept[::-1].casefold()` and added a comment saying why.
- `test_basic` now also asserts `is_palindrome("İpİ")` and `is_palindrome("ssß")`. There is still one test, as the story asks. With the old function code, `test_basic` fails, and with the fix it passes.
- Ran `pytest`: 128 passed. The docstring examples pass by hand (5 attempted, 0 failed). By hand, `"İ"`, `"ŉaŉ"`, `"ssß"`, `"!!"`, `""` and `"Ab½a"` return True, and `"hello"` returns False.
