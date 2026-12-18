# QA-20261218-S5 — `initials()` in `qa/`

## Context

The story asks for `qa/qa_20261218_s5_initials.py` with `initials(name)`, which returns
the upper-case first letter of each word, plus a unit test.
Acceptance: `initials('ada lovelace') == 'AL'`. Change no other file.

What I checked in the checkout (`roeeoz/play1`, branch `halo/feat/6b3622c8-20261218-115621`):
- `qa/` holds loose QA scripts and notes (`*.sh`, `*.md`, two dated subfolders). It has
  no Python files and no `__init__.py`. It is not a package and is not installed.
- The repo's only pytest settings are in `pyproject.toml`:
  `testpaths = ["tests"]` and `addopts = "-q"`. No `--import-mode` is set, and the repo
  tracks no `conftest.py`, `pytest.ini`, `setup.cfg` or `tox.ini`.
- CI (`.github/workflows/ci.yml`, `test` job) runs a bare `pytest`, and so does the gate
  in `.factory/testing.md`. Both collect only `tests/`.
- `tests/` imports only the installed `testbed_utils` / `guestbook` packages and does not
  touch `sys.path` (`.factory/testing.md`). A test in `tests/` could not import a module
  in `qa/` without breaking that rule.
- `.gitignore` already covers `*.egg-info/`, `__pycache__/` and `.pytest_cache/`.
  Installing the package and running pytest therefore leaves no untracked files.
- No `initials` helper exists anywhere in the repo.

## Changes (two new files, both in `qa/`; no existing file changes)

1. **`qa/qa_20261218_s5_initials.py`**, in the style of the `src/testbed_utils/textutils.py`
   helpers (type hints, a docstring with a `>>>` example):

   ```python
   """QA-20261218-S5: initials helper."""


   def initials(name: str) -> str:
       """Return the upper-case first letter of each word in *name*.

       >>> initials("ada lovelace")
       'AL'
       """
       return "".join(word[0].upper() for word in name.split())
   ```

   `str.split()` with no argument splits on any run of whitespace, so it never yields an
   empty word and `word[0]` is always safe.

2. **`qa/test_qa_20261218_s5_initials.py`**: one unit test, the acceptance case only:

   ```python
   from qa_20261218_s5_initials import initials


   def test_initials_acceptance():
       assert initials("ada lovelace") == "AL"
   ```

   The import needs no `conftest.py` and no `sys.path` code. `qa/` has no `__init__.py`,
   and the repo sets no `--import-mode`. pytest's default `prepend` mode therefore puts
   `qa/` on `sys.path` before it imports the test.

## Departures from the story / open points for the developer

- **The repo's gate does not run the test.** "Change no other file" rules out adding
  `qa` to `testpaths` in `pyproject.toml`. So bare `pytest` and the CI `test` job do not
  collect this test, and nothing re-checks the acceptance criterion after merge. The test
  runs only when its path is given (see Verification). If CI must run it, that means a
  one-line `testpaths` change, which the story would have to allow.
- **"(pause)" in the title** has no stated meaning in the story. The plan assumes it is
  not an instruction to hold the work. If it is, the developer should not approve yet.
- **Implementation log**: the build writes `stories/6b3622c8/implementation-log.md` in the
  story's plan folder. That file is platform-managed story documentation, not repository
  code, and the platform opens no merge request for plan-folder changes alone. I read
  "change no other file" as covering code, so the log is still written.

## Out of scope

No changes to `src/`, `tests/`, `pyproject.toml`, the README or CI.

## Verification

From the repo root `/workspace/play1-79db628f23`:

1. `pip install -q -e ".[test]"`: the local gate's install, from `.factory/testing.md`.
   Its build output (`*.egg-info`) is gitignored.
2. `pytest qa/test_qa_20261218_s5_initials.py`: the test passes.
3. `pytest`: the existing gate stays green.
4. `git status --short`: outside `stories/6b3622c8/`, the only changes are the two new
   `qa/` files.
