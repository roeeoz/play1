# Plan — e2e-openruns initials (story beb72884)

## Context
The story asks for a small text helper: `initials(name: str) -> str` in
`src/testbed_utils/textutils.py`, returning the upper-case first letter of
each word, plus one small unit test.

## The change — repository `play1`
- `src/testbed_utils/textutils.py`: add `initials(name: str) -> str` after
  `word_count`, with a docstring carrying a `>>>` example like the module's
  other helpers (`slugify`, `truncate`, `word_count` each have one):
  `>>> initials("ada lovelace")` → `'AL'`.
  Implementation: trim the name first, as the developer asked, then take
  the first letter of each word:
  `"".join(word[0].upper() for word in name.strip().split())`.
  The example is documentation only: pytest's config in `pyproject.toml` is
  `testpaths = ["tests"]`, `addopts = "-q"`, with no `--doctest-modules`, and
  there is no `pytest.ini`, `setup.cfg`, `tox.ini` or `conftest.py`, so
  doctests are not collected and the change adds exactly one test.
- `tests/test_textutils.py`: import `initials` alongside the existing
  `slugify, truncate, word_count` import and add a `TestInitials` class with
  one test, `test_basic`: `initials("  ada  lovelace byron  ") == "ALB"`
  (lower-case input, surrounding spaces and a double space). It checks the
  result for a name with surrounding spaces, the upper-casing and the word
  split; it cannot tell whether `.strip()` is present, since `str.split()`
  gives the same result without it.

## Decisions
- **Trim first (developer's request, beyond the story):** surrounding
  whitespace is stripped with `name.strip()` before the name is split.
  `str.split()` already ignores it, so the trim does not change any result;
  it is kept explicit because the developer asked for it.
- **What a word is:** whitespace-separated, via `str.split()`, the same
  definition `word_count` in the same module uses. Repeated whitespace
  between words is ignored; an empty or all-whitespace string returns `""`.
  Hyphens and other punctuation are not separators
  (`"jean-luc picard"` → `"JP"`).
- **No separator** between letters (`"AL"`, not `"A.L."` or `"A L"`): the
  story says only "the upper-case first letter of each word".
- No input validation beyond the type hint; no exceptions raised.

## Tests
- The one new test above, in `tests/test_textutils.py`.
- Check: from the repo root, `pip install -e ".[test]"` then `pytest` — the
  commands `.factory/testing.md` and the README's "Local development" section
  name. The repo has no lockfile (only `pyproject.toml`), so the editable
  install is its own setup.
- The local `pytest` run is the plan's only evidence. `.factory/testing.md`
  describes a `.github/workflows/ci.yml` gate, but neither this work branch
  nor the target branch `e2e-open-runs/upgrade` (same commit, `5442986`)
  holds a `.github/` folder, a Jenkinsfile or any other CI file, so no
  provider check will run on the merge request.

## Left out (departures from a wider reading of the story)
- Not exported from `testbed_utils/__init__.py` / `__all__`: the story names
  only `textutils.py`. Note that `slugify`, `truncate` and `word_count` are
  all exported there, so `initials` will be importable only as
  `testbed_utils.textutils.initials`. Adding it is a two-line follow-up
  (import + `__all__` entry) if the developer wants it to match.
- No edge-case tests beyond the one: the story asks for "one small unit test".
- No README change.
