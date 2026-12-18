# Plan — QA-20261218-S6: whisper() in qa/ (argo controls)

## Context
The story asks for a new standalone Python module `qa/qa_20261218_s6_whisper.py` that
exposes `whisper(text)` → the text lower-cased with `'...'` appended, plus a unit test.
Acceptance: `whisper('HI') == 'hi...'`. Change no other file.

Repo: `play1-79db628f23` (branch `halo/feat/f6ad2693-20261218-115510`, target `main`).
Gate (`.factory/testing.md`, `.github/workflows/ci.yml` job `test`):
`pip install -e ".[test]"` then `pytest` from the repo root.

## Open dependency for approval (decide before the build)
The repo's MR layout gate, `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`, has
rule 1: "Python source lives under `src/`; tests live under `tests/`." A broken rule is
reported as a `blocker` (`PLAY-G1`), and the gate fails on any blocker. The story names
`qa/qa_20261218_s6_whisper.py` explicitly, so the plan creates the file at that path. That
file breaks rule 1, so the layout gate should fail on the MR. Before approving, the
developer has two choices:
- **(a)** accept a PLAY-G1 finding on this MR (the default this plan builds), or
- **(b)** change the story's path to somewhere under `src/`.

## Changes: exactly two new files, nothing else
The plan folder `stories/f6ad2693/` (plan.md, implementation-log.md) is the platform's
record, not part of this change. Per the platform, a story whose only changes are in the
plan folder opens no MR, and those files are not counted against "change no other file".
No file outside the plan folder other than the two below is created or modified.

### 1. `qa/qa_20261218_s6_whisper.py` (new)
```python
"""QA-20261218-S6: whisper helper."""


def whisper(text: str) -> str:
    """Return *text* lower-cased with '...' appended."""
    return text.lower() + "..."
```
Same behaviour as the existing `testbed_utils.textutils.whisper`
(`src/testbed_utils/textutils.py:64`). The new file is self-contained and does not import
from there, because the story puts the function in this file and `qa/` is not a package.

### 2. `tests/test_qa_20261218_s6_whisper.py` (new)
Location: `pyproject.toml` has `[tool.pytest.ini_options] testpaths = ["tests"]`, and gate
rule 1 says "tests live under `tests/`". A test in `tests/` is collected by the CI `pytest`
step and meets rule 1. A test in `qa/` would do neither.

It follows the existing `tests/test_qa_*.py` convention
(`REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`). It loads
`qa/qa_20261218_s6_whisper.py` by path with `importlib.util.spec_from_file_location`, with no
`sys.path` change and no `conftest.py`. It has a single test, the acceptance case:
`assert whisper("HI") == "hi..."`.

## Verification
From the repo root:
```
pip install -q -e ".[test]" && pytest            # whole suite green, new test included
pytest tests/test_qa_20261218_s6_whisper.py -v   # 1 passed
git diff --name-status main -- . ':!stories/f6ad2693'
#   expect exactly:
#   A  qa/qa_20261218_s6_whisper.py
#   A  tests/test_qa_20261218_s6_whisper.py
```
