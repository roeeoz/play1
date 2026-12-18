# Plan — QA-20261218-S6: `shout()` in `qa/` (sandbox controls)

## Context
The story asks for a new Python module `qa/qa_20261218_s6_shout.py` exposing
`shout(text)`, which returns the text upper-cased with exactly one `!` appended,
plus a unit test. Acceptance: `shout('hi') == 'HI!'`. No other file may change.

Repo facts I checked by reading the files (repo `roeeoz/play1`, branch
`halo/feat/43e45d98-20261218-115425`, target `main`):
- Gate: `.factory/testing.md` → `pip install -e ".[test]" && pytest`, which CI
  runs as the `test` job in `.github/workflows/ci.yml`. `pyproject.toml` sets
  `[tool.pytest.ini_options] testpaths = ["tests"]` and `addopts = "-q"`. There
  is no conftest. A bare `pytest` therefore collects only `tests/`, so a test
  file in `qa/` would not run in CI.
- Every existing test lives in `tests/`, including the ones covering `qa/` files
  (`tests/test_qa_20261203_s1.py`, `tests/test_qa_s3_greeting.py`). They find
  the `qa/` file from `pathlib.Path(__file__).resolve().parent.parent / "qa" / ...`.
- `qa/` has no Python file yet, only `.sh` and `.md` files.
- `src/testbed_utils/textutils.py:55` already has `shout()` with the same
  behaviour (`text.upper() + "!"`).
- The merge-request layout gate (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`,
  slot `mr-gate`) has rule 1: "Python source lives under `src/`; tests live
  under `tests/`". Any broken rule is a `blocker` finding, and any blocker makes
  `pass: false`.

## Departures and decisions (developer to confirm)
1. **Expected gate failure.** The module stays at `qa/qa_20261218_s6_shout.py`
   because the story names that exact path. As a result, the repo layout gate is
   expected to report **`PLAY-G1` (blocker), with `pass: false`** on the merge
   request. The gate file does not say whether that blocks the merge or only
   shows up as a failed check. That is for the developer to accept or decide on.
   The build will not move the file to `src/` to avoid the failure.
2. **Test location.** The story says "plus a unit test" without naming a place.
   The test goes in `tests/test_qa_20261218_s6_shout.py`, where the gate's
   `testpaths` collects it and which satisfies the tests half of PLAY-G1. This
   reads "Change no other file" as: the only code changes are these two new
   files, and no existing file is edited. If the developer wants the test in
   `qa/` instead, it would not run under the gate unless `pyproject.toml`
   changed, and the story forbids that change.
3. **Plan folder.** `stories/43e45d98/` (`plan.md`, and the build's
   `implementation-log.md`) is written by the platform as the story's own record
   and is not counted as a code change: a change that touches only that folder
   opens no merge request. The build does not otherwise touch it. The story's
   "no other file" rule is applied to the code. If the developer wants those
   files kept off this branch, that is a platform setting, not part of this build.
4. **Self-contained module.** The module does not import
   `testbed_utils.textutils.shout`. That keeps the qa sandbox file free of any
   package dependency, and it is one line.

## Changes (two new files; no existing file edited)

### `qa/qa_20261218_s6_shout.py`
```python
"""QA-20261218-S6: shout helper."""


def shout(text: str) -> str:
    """Return the text upper-cased with one '!' appended."""
    return text.upper() + "!"
```

### `tests/test_qa_20261218_s6_shout.py`
`qa/` is not a package, so the test loads the module by file path with
`importlib.util.spec_from_file_location`, following the existing
`REPO_ROOT / "qa"` pattern. It needs no conftest and no `sys.path` changes.
```python
import importlib.util
import pathlib

MODULE_PATH = pathlib.Path(__file__).resolve().parent.parent / "qa" / "qa_20261218_s6_shout.py"
_spec = importlib.util.spec_from_file_location("qa_20261218_s6_shout", MODULE_PATH)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
shout = _module.shout


def test_shout_hi():
    assert shout("hi") == "HI!"
```

## Verification
From the repo root (`/workspace/play1-79db628f23`):
1. `pip install -q -e ".[test]" && pytest`: the whole suite passes, including
   `test_shout_hi`.
2. `pytest tests/test_qa_20261218_s6_shout.py -v`: 1 passed.
3. `git diff --name-only main...HEAD -- . ':!stories/43e45d98'` lists exactly
   `qa/qa_20261218_s6_shout.py` and `tests/test_qa_20261218_s6_shout.py`. No
   existing file is modified, and there is no `CI_FAIL` marker.
4. Gate check by hand against the repo-gate rules: rule 2 (shell scripts) and
   rule 3 (file size) pass, and rule 1 is the known PLAY-G1 finding from
   decision 1. The build records this in the implementation log.
