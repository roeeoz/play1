# Plan: QA-20261218-P2, `count_vowels()` in `qa/`

## Context
The story asks for one new file, `qa/qa_20261218_p2_vowels.py`. It holds `count_vowels(text)`, which returns how many vowels (a, e, i, o, u, upper or lower case) are in `text`, and **one test** for it. The story also says **"Change no other file."**

The closest earlier story is PLAY-207 (`qa/qa_20261218_s2_reverse.py`, commit 77fe740). It put its tests in a second file, `qa/test_qa_20261218_s2_reverse.py`. This story names one file and allows no other change, so **the single test goes in the same module**.

## Change: one new file in the repository's code, nothing else
`qa/qa_20261218_p2_vowels.py`. It follows `qa/qa_20261218_s2_reverse.py`, which has a module docstring with the story id, a typed function and a docstring:

```python
"""QA-20261218-P2: count the vowels in a string."""

VOWELS = frozenset("aeiou")


def count_vowels(text: str) -> int:
    """Return the number of vowels (a, e, i, o, u, case-insensitive) in *text*.

    Only those five letters count: "y" and accented letters do not, and an
    empty string has 0 vowels.
    """
    return sum(1 for ch in text.lower() if ch in VOWELS)


def test_count_vowels():
    assert count_vowels("AEIOU and xyz") == 6
```

- **Exactly one test:** `test_count_vowels`. The docstring has no `>>>` example, so nothing in the file runs as a second check.
- The test input covers upper case, lower case and non-vowels, including `y`.

## Story workspace documents (not a code change)
The platform keeps the story's documents in the plan folder `stories/8349ae77/`: this `plan.md`, and the `implementation-log.md` that the build writes after it builds. The platform's own rule is that a commit touching only the plan folder opens no merge request. These files are the platform's record of the story, not part of the requested change, so "change no other file" covers the code outside `stories/8349ae77/`. PLAY-207 handled its own plan folder the same way. The verification below lists the plan folder separately, so it stays visible.

## Checked repository facts behind the limitations
- `pyproject.toml` has `[tool.pytest.ini_options] testpaths = ["tests"]`. The `test` job in `.github/workflows/ci.yml` runs `pip install -e ".[test]"` and then a bare `pytest`. **So CI does not collect this test.** It runs only when someone passes the file to pytest by hand. Changing `testpaths` would change a second file.
- Rule 1 of `.factory/plugins/claims-dev/skills/repo-gate/SKILL.md` reads: "Python source lives under `src/`; tests live under `tests/`." A file in `qa/` breaks that rule. PLAY-207's files in `qa/` were flagged for the same reason (PLAY-G1, recorded in `stories/PLAY-207/implementation-log.md`), and it was merged anyway. **This layout conflict goes to the developer before the build.** The plan keeps the path the story names. If the developer wants the file in `src/` and the test in `tests/`, the story's scope has to change first.
- `.factory/testing.md` gives the local gate as `pip install -q -e ".[test]" && pytest`. It says, and `pyproject.toml` and `ci.yml` confirm, that no linter, formatter, type checker or coverage tool is configured. So no lint step runs.

## Steps for the build
1. On branch `halo/feat/8349ae77-20261218-123838`, create the file above. Commit it as `QA-20261218-P2: add count_vowels() in qa/ with test`.
2. Write `stories/8349ae77/implementation-log.md` in the plan folder (see above). In it, record the checks and the open layout-gate conflict.

## Verification
Run these from the repo root after `pip install -q -e ".[test]"`:
- `pytest qa/qa_20261218_p2_vowels.py`: 1 passed.
- `pytest`: the existing suite still passes. This is the CI gate, and it does not collect the new test.
- `git diff --name-only main...HEAD -- . ':!stories/8349ae77'` must list only `qa/qa_20261218_p2_vowels.py`.
- `git diff --name-only main...HEAD -- stories/8349ae77` must list only the plan folder's own documents.
