# PLAY-197 — add `mode()` and `trimmed_mean()` to numutils

## Context

Story PLAY-197 (e2e verification run, repo `roeeoz/play1`) asks for two new
summary helpers in `src/testbed_utils/numutils.py`, next to `mean`, `median`
and `percentile`, with doctests and pytest tests. Target branch `main`; work
branch `halo/feat/play-197-20261207-233644`. Auto mode: no approval before the
build, so every decision is recorded below for the MR reviewer.

Repo rules read: no CLAUDE.md / AGENTS.md; `.factory/testing.md` says the only
gate is `pip install -e ".[test]" && pytest` (no linter/formatter/type checker).
No `.factory/memory/`.

## Files to change

1. `src/testbed_utils/numutils.py` — add the two functions (after `percentile`)
   and one message constant.
2. `tests/test_numutils.py` — new test classes, and update the existing
   public-function inventory test (it asserts the exact set of public
   functions, so it **must** change or the suite goes red).

No other repository code changes. `src/testbed_utils/__init__.py` is **not**
touched (see Decisions). Separately, the build keeps its log in the story's
plan folder (`stories/PLAY-197/implementation-log.md`); that is the factory's
own record, which the platform requires next to `plan.md`, not part of the
code change.

Facts checked in the current code (so the reviewer need not take them on
trust):
- `_EMPTY_MSG = "numbers must not be empty"`; existing tests match it with
  `match="must not be empty"`.
- `TestDocstringExamples.test_every_public_function_is_covered` asserts
  `{f.__name__ for f in public_functions()} == {"mean", "median", "percentile"}`,
  where `public_functions()` collects every public function defined in
  `numutils` — it goes red as soon as `mode` exists, so it must be updated.
- `TestPackageExports.test_root_import_and_all` checks a fixed list (imports
  `mean`/`median`/`percentile` from the root and checks those three names in
  `__all__`); it does not derive anything from the module, so not exporting
  the new names leaves it green.

## Implementation — `numutils.py`

Follow the module's existing style: `Iterable[float]` input, materialise /
sort first, empty check with the shared `_EMPTY_MSG`, then argument range
check (same order as `percentile`), short docstring with a `>>>` example.

- Add `import math`, `from collections import Counter` and
  `from fractions import Fraction` (stdlib; module stays pure Python).
- Add constant `_PROPORTION_MSG = "proportion must be at least 0 and below 0.5"`
  beside `_EMPTY_MSG` / `_RANGE_MSG`.

```python
def mode(numbers: Iterable[float]) -> float:
    """Return the most common value in *numbers*.

    When several values are equally common, the smallest of them is returned.

    >>> mode([1, 2, 2, 3])
    2
    >>> mode([3, 1, 3, 1])
    1
    """
    counts = Counter(numbers)
    if not counts:
        raise ValueError(_EMPTY_MSG)
    top = max(counts.values())
    return min(value for value, count in counts.items() if count == top)


def trimmed_mean(numbers: Iterable[float], proportion: float) -> float:
    """Return the mean of *numbers* after trimming both ends.

    ``proportion`` of the values (rounded down to whole values) is dropped
    from each end of the sorted input. *proportion* must be at least 0 and
    below 0.5.

    >>> trimmed_mean([1, 2, 3, 4, 100], 0.2)
    3.0
    """
    data = sorted(numbers)
    if not data:
        raise ValueError(_EMPTY_MSG)
    if not 0 <= proportion < 0.5:
        raise ValueError(_PROPORTION_MSG)
    # Exact arithmetic: 0.29 * 100 must cut 29, not float's 28.999... -> 28.
    cut = math.floor(Fraction(str(proportion)) * len(data))
    return mean(data[cut : len(data) - cut])
```

Notes:
- `trimmed_mean` reuses the module's own `mean`. Because `proportion < 0.5`,
  `cut < len/2`, so at least one value always remains — `mean` never sees an
  empty slice.
- The cut is computed exactly: `Fraction(str(proportion))` takes the
  proportion as written (`0.29` → 29/100), so "rounded down to whole values"
  holds for inputs like `n=100, proportion=0.29` (cuts 29), where
  `int(100 * 0.29)` would give 28. `str()` also accepts `int`, `Decimal` and
  `Fraction` proportions. The range check runs first, so NaN never reaches
  `Fraction`.
- `not 0 <= proportion < 0.5` also rejects NaN.

## Tests — `tests/test_numutils.py`

Extend the import line with `mode, trimmed_mean`, and add, in the file's
class-per-function style:

- `TestMode`: `mode([1, 2, 2, 3]) == 2` (AC1); `mode([3, 1, 3, 1]) == 1`
  tie → smallest (AC1); single element; all-distinct returns the minimum;
  accepts a generator/iterable; `mode([])` raises `ValueError`
  matching `"must not be empty"`.
- `TestTrimmedMean`: `trimmed_mean([1, 2, 3, 4, 100], 0.2) == 3.0` (AC2);
  `trimmed_mean([1, 2, 3], 0) == 2.0` (AC2); rounding down
  (`trimmed_mean([1, 2, 3, 4], 0.2) == 2.5` — 0.8 rounds to 0, nothing cut);
  unsorted input is sorted first; exact cut for
  `n=100, proportion=0.29`:
  `trimmed_mean([0] * 29 + [1] * 42 + [1000] * 29, 0.29) == 1.0`
  (a cut of 28 would leave a 0 and a 1000 in and give a different mean); `0.5` and `-0.1` raise `ValueError`
  matching `"below 0.5"` (AC3); `trimmed_mean([], 0.1)` raises with
  `"must not be empty"`.
- Update `TestDocstringExamples.test_every_public_function_is_covered` to the
  set `{"mean", "median", "percentile", "mode", "trimmed_mean"}`. The other two
  doctest tests then automatically require and run the new `>>>` examples (AC4).

## Decisions / assumptions (for the MR reviewer)

1. **No package-root export.** The story names only `numutils.py` and
   `tests/test_numutils.py`; `mean`/`median`/`percentile` are re-exported from
   `testbed_utils/__init__.py` and `__all__`, but adding the new names there is
   outside the stated scope. Kept out (conservative, trivially added later);
   callers use `from testbed_utils.numutils import mode, trimmed_mean`.
   `TestPackageExports` is left unchanged.
2. **Validation order in `trimmed_mean`:** empty check first, then the range
   check — same as `percentile`. So `trimmed_mean([], 0.7)` reports the
   empty-input message. The story only requires both cases raise `ValueError`.
3. **New message** `"proportion must be at least 0 and below 0.5"` (story gives
   none); worded from the story's own rule.
4. **Exact cut count:** computed with `Fraction(str(proportion))`, not
   `int(n * proportion)`, so float error never drops one value too few.
5. `mode` returns the value as given (an `int` stays an `int`), matching how
   `median` returns an element for odd lengths. `statistics.mode` is not used
   because it breaks ties by first occurrence, not smallest value.

## Verification

From the repo root:

```bash
pip install -q -e ".[test]" && pytest
python -m doctest -v src/testbed_utils/numutils.py
```

All tests green, including the updated inventory test and the doctest runner
in `TestDocstringExamples`. The build records the run in its plan-folder log
as the factory requires.
