## Summary

- `play1`: added `qa/20261223b-s3/notice.html`, a small complete HTML5 page with the `<h1>` "Closed on Friday", and `tests/test_qa_20261223b_s3_notice.py`, which reads the file, parses it with the standard library's `html.parser`, and checks that the only `<h1>` is "Closed on Friday". No other file changed. No new dependency.
- No departures from the plan.
- Verified: `pip install -e ".[test]" && pytest` passes (185 passed). The CI result at the head commit is the record.

## Log

- Built as the plan says: the page's contents are exactly the plan's markup. The test follows `tests/test_qa_20261223b_s3_motto.py`.
- Ran `pip install -q -e ".[test]" && pytest` from the repo root, in the turn's virtualenv: 185 passed.
- Checked that the test can fail: I changed the heading to "Open" and the new test failed. I put the heading back and it passed.
- Build leftovers (`.pytest_cache/`, `src/testbed_utils.egg-info/`) are git-ignored and were not committed.
