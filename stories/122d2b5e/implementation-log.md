# Implementation log — 122d2b5e: `slug_case_pe` helper

## What was done
- `src/testbed_utils/slug_case_pe.py` (new): `slug_case_pe(text: str) -> str`
  returns `"_".join(text.lower().replace("-", " ").split())`.
- `tests/test_slug_case_pe.py` (new): the eight cases the plan lists (basic,
  mixed case, whitespace runs/tabs/newlines/ends, single word, empty string,
  hyphen as separator, hyphen runs mixed with spaces and at the ends,
  hyphens only).

One commit: `122d2b5e: add slug_case_pe helper with tests`. No other file
outside the plan folder changed.

## Departures
- None from the plan. The plan itself goes beyond the story on purpose:
  **hyphens also separate words** (`"Foo-Bar baz"` → `"foo_bar_baz"`), added at
  the developer's request. A run of hyphens/spaces is one separator, end
  hyphens are dropped, `"---"` → `""`, and only ASCII `-` counts. The tests pin
  these choices.
- As the plan says, the helper is not re-exported from
  `testbed_utils/__init__.py`; import it as
  `from testbed_utils.slug_case_pe import slug_case_pe`.

## Verification (in the turn's virtualenv, Python from the pod)
- `pip install -q -e ".[test]" && pytest` → `182 passed`.
- `python -c "from testbed_utils.slug_case_pe import slug_case_pe as f; print(repr(f('A  b-C')), repr(f('')))"`
  → `'a_b_c' ''`.
- The repo has no linter or formatter (`.factory/testing.md`).

## Not verified here
- The CI run on the merge request's head commit is the record of the result.

## Round 2: the factory's check findings
- **F-b8459d96 (fixed):** added `test_non_ascii_dash_is_kept`
  (`slug_case_pe("A–B") == "a–b"`), which pins the plan's last hyphen choice:
  only the ASCII `-` separates words. Commit
  `122d2b5e: pin that only the ASCII hyphen separates words`.
  `pip install -q -e ".[test]" && pytest` → `183 passed`.
- **F-e704e897 (left open, for the person who merges):** hyphens split words,
  which goes beyond the story's text ("whitespace-separated words … Nothing
  else"). I kept it. The developer asked for it during planning, and the
  approved plan names it as a deliberate addition beyond the story. Removing it
  would undo a decision the developer approved, so that call is not mine to
  make. If the story is meant to stand as published, the change is small:
  drop `.replace("-", " ")` in `src/testbed_utils/slug_case_pe.py`, then delete
  the four hyphen tests (`test_hyphen_separates_words`,
  `test_hyphen_runs_mixed_with_spaces_and_at_ends`, `test_hyphens_only`,
  `test_non_ascii_dash_is_kept`). Otherwise the published story should be
  updated to say hyphens split words too.

## Round 3
- **F-e704e897 is still left open, and nothing changed in the code.** The finding came back
  with the same content. Hyphen splitting stays as the developer asked and
  approved in the plan. The person who merges decides, as described in round 2:
  keep it and update the story, or remove the `.replace` call and the four
  hyphen tests.

## Round 4: a request from the story chat
- Added `test_digits_stay` (`slug_case_pe("A1 b2") == "a1_b2"`) to
  `tests/test_slug_case_pe.py`, as asked; nothing else changed. Commit
  `122d2b5e: add test_digits_stay`.
  `pip install -q -e ".[test]" && pytest` → `184 passed`.
- F-e704e897 (hyphen splitting beyond the story) stays open for the person who
  merges, as described in rounds 2 and 3.

## Round 5
- F-e704e897 came back unchanged and is still left open; the code is unchanged.
  Hyphen splitting was asked for and approved by the developer in the plan.
  The person who merges decides whether to keep it (and update the story) or
  remove it (drop `.replace("-", " ")` and the four hyphen tests), as described
  in round 2.

## Round 6: a request from the story chat
- Added `assert slug_case_pe("Q") == "q"` to `test_digits_stay` in
  `tests/test_slug_case_pe.py`, as asked. Commit
  `122d2b5e: add single-letter assert to test_digits_stay`.
  `pip install -q -e ".[test]" && pytest` → `184 passed`.
- F-e704e897 (hyphen splitting beyond the story) stays open for the person who
  merges, as described in round 2.

## Round 7
- F-e704e897 came back unchanged and is still left open; the code is unchanged.
  Hyphen splitting was asked for and approved by the developer in the plan, so
  removing it is not this build's call. The person who merges decides: keep it
  (and update the story) or remove it (drop `.replace("-", " ")` and the four
  hyphen tests), as described in round 2.

## Round 8: a request from the story chat
- Added `test_two_spaces` (`slug_case_pe("a  b") == "a_b"`) to
  `tests/test_slug_case_pe.py`, as asked. Commit
  `122d2b5e: add test_two_spaces`.
  `pip install -q -e ".[test]" && pytest` → `185 passed`.
- F-e704e897 (hyphen splitting beyond the story) stays open for the person who
  merges, as described in round 2.

## Round 9
- F-e704e897 came back unchanged and is still left open; the code is unchanged.
  Hyphen splitting was asked for and approved by the developer in the plan, so
  removing it is not this build's call. The person who merges decides: keep it
  (and update the story) or remove it (drop `.replace("-", " ")` and the four
  hyphen tests), as described in round 2.
