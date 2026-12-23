# QBS4-3 — QA-20261223B-S4 Y beta note

## Context
Story QBS4-3 adds a beta note that builds on the alpha note from QBS4-2. QBS4-2 is Done. Its merge, `d24db00`, is the head this story's branch was cut from.

I checked `qa/20261223b-s4/alpha.txt` at that head with `od -c`. It is exactly `alpha one\n`: one line, ending in LF.

## Change (repository `play1`)
1. **Create `qa/20261223b-s4/beta.txt`** with the exact bytes `beta after alpha one\n`: `"beta after "` followed by alpha's full text, its trailing LF included. Write it with LF endings, not CRLF.
2. **Create `tests/test_qa_20261223b_s4_beta.py`**, modelled on `tests/test_qa_20261223b_s4_alpha.py`. It uses the same `REPO_ROOT` from `pathlib`, has `ALPHA` and `BETA` paths, and reads with `encoding="utf-8"`.
   - `test_beta_file_exists`: `assert BETA.is_file()`.
   - `test_beta_text`: `assert BETA.read_text(encoding="utf-8") == "beta after " + ALPHA.read_text(encoding="utf-8")`.

## Decisions
- **The test compares full text, not lines.** Acceptance criterion 2 is that beta's text equals `beta after ` followed by alpha's text, and an exact comparison checks that as written. A missing or extra newline in beta, or a different line ending, fails the test.
- **No condition on `alpha.txt` itself.** The test does not require alpha to stay one line, because `alpha.txt` belongs to QBS4-2.
- **The expected value is derived from `alpha.txt`, not hard-coded.** The story's literal line (`beta after alpha one`) and the derived text agree at today's content.

## Tests / verification
- `pip install -q -e ".[test]" && pytest`, the repo's gate from `.factory/testing.md`. Also run `pytest tests/test_qa_20261223b_s4_beta.py -v`.
- `od -c qa/20261223b-s4/beta.txt` must show exactly `beta after alpha one\n`.
- `git status` must show only the two new files outside `stories/QBS4-3/`.

## Left out
- Nothing else changes: no edits to `alpha.txt`, the alpha test, CI or the docs (acceptance criterion 3).

## Departures from the story
- None.
