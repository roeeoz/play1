# Plan — e2e-pe20261216: `slug_case_pe` helper

## Context
The story asks for one small Python helper, `slug_case_pe(text)`, in its own new
module in `roeeoz/play1`, with pytest tests. It lower-cases the text and joins
its whitespace-separated words with underscores; `""` gives `""`. Nothing else.

The developer has since asked for one addition, which this plan includes and
which goes beyond the story's text: **hyphens also separate words**, so
`"Foo-Bar baz"` gives `"foo_bar_baz"`.

Repo: `/workspace/play1-79db628f23`, branch `halo/feat/122d2b5e-20261216-201544`
(target `main`). Package `testbed_utils` uses a `src/` layout, so tests import
through the installed package (`.factory/testing.md`). The gate is `pytest`
(`pip install -e ".[test]" && pytest`), with no linter or type checker.

## Changes (2 new files, nothing else)

1. **`src/testbed_utils/slug_case_pe.py`** (new). Style follows the existing
   helpers in `src/testbed_utils/textutils.py` (type hints, docstring). The
   docstring is plain, with no `>>>` example, so every check stays in the test
   file. pytest here runs with `addopts = "-q"` only and does not collect
   doctests either way:
   ```python
   """slug_case_pe helper."""


   def slug_case_pe(text: str) -> str:
       """Return *text* lower-cased, its words (split on whitespace and hyphens) joined by underscores."""
       return "_".join(text.lower().replace("-", " ").split())
   ```
   Each hyphen is turned into a space first. Then `str.split()` with no argument
   splits on runs of any whitespace and drops whitespace at the ends. So runs of
   hyphens and spaces count as one separator (`"a - b"` and `"a--b"` give
   `"a_b"`), hyphens at the ends are dropped (`"-a-"` gives `"a"`), and `""`,
   whitespace-only and hyphen-only input all give `""`. Only the ASCII hyphen
   `-` (U+002D) is a separator; other dashes such as `–` are kept like any other
   punctuation.

   **Hyphen edge cases: the plan's choices, for the developer to confirm.** The
   developer asked that hyphens separate words but did not say how the edge
   cases behave. The plan treats a hyphen exactly as it treats whitespace:
   - a run of hyphens (and hyphens mixed with spaces) is one separator:
     `"a--b"` → `"a_b"`, not `"a__b"`;
   - hyphens at the ends are dropped: `"-a-"` → `"a"`;
   - hyphens only give an empty string: `"---"` → `""`;
   - only the ASCII `-` separates; `–`, `—` and other dashes are kept.

   The tests below pin these choices. If the developer wants a different one
   (for example one underscore per hyphen), the build changes both the code and
   the matching test cases.

2. **`tests/test_slug_case_pe.py`** (new), importing
   `from testbed_utils.slug_case_pe import slug_case_pe`, with these cases:
   - `"Hello World"` → `"hello_world"`
   - mixed case and several words: `"Make IT Work"` → `"make_it_work"`
   - runs of whitespace, tabs and newlines, and leading/trailing space:
     `"  a \t b\nc  "` → `"a_b_c"`
   - a single word: `"Word"` → `"word"`
   - empty string: `""` → `""`
   - hyphens as separators: `"Foo-Bar baz"` → `"foo_bar_baz"`
   - hyphen runs, hyphens mixed with spaces, and hyphens at the ends:
     `"-a--b - c-"` → `"a_b_c"`
   - hyphens only: `"---"` → `""`

## Deliberately not done
- Not exported from `src/testbed_utils/__init__.py` and not added to `__all__`.
  The story says "in its own new file … Nothing else", so the public import is
  `testbed_utils.slug_case_pe.slug_case_pe`. (Earlier helpers live in
  `textutils.py` and are re-exported. Adding the export is a one-line follow-up
  if the developer wants it.)
- No README, CLI or pyproject changes. Punctuation other than the hyphen is
  kept as-is (unlike `textutils.slugify`): the story asks only for lower-casing
  and joining with underscores, and the developer added only hyphens.

## Commit
One code commit on the work branch, with a message such as
`122d2b5e: add slug_case_pe helper with tests`, containing only the two files
above.

**Plan folder in the MR: a departure from "Nothing else", for the developer to
approve.** The MR will also list the story's plan folder, `stories/122d2b5e/`:
- `plan.md` is already on the work branch. The platform committed it as
  `b671461 docs(122d2b5e): plan` before the build.
- The factory's build stage must write `implementation-log.md` in the same
  folder.

Neither file is a choice this plan makes, and neither can be moved to another
branch from here: the platform decides where they live and pushes the branch.
Earlier helper stories merged the same way. For example, `c032df9` (SBA-3)
carries `stories/SBA-3/`.

The code change itself stays as the story says: the only files outside the plan
folder are the two named above. To keep the plan folder out of `main`, a person
can drop it from the MR before merging, or the platform's handling of plan
folders can change. Both are outside this story.

## Verification
From the repo root: `pip install -q -e ".[test]" && pytest`. The suite must pass,
including `tests/test_slug_case_pe.py`. Quick check:
`python -c "from testbed_utils.slug_case_pe import slug_case_pe as f; print(repr(f('A  b-C')), repr(f('')))"`
should print `'a_b_c' ''`.
