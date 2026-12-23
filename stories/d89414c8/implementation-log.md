## Summary

- `play1`: the greeting page served on :8000 (`qa/qa_20261218_s1_web.py`) shows one new line, `<p id="s3-line" class="qa-line">Hello from QA-20261223-S3</p>`, right under the existing "Served from the story preview" paragraph.
- The text is kept in the new file `qa/20261223-s3/greeting.txt`. The page reads it on every request, from a path relative to the module (`S3_GREETING_PATH`), so it works from any working directory.
- One new test, `tests/test_qa_20261223_s3_greeting.py`. It checks the shipped line and where it sits, and it points `S3_GREETING_PATH` at a temporary file to show the line really comes from the file.
- No departures from the plan. The `id`/`class` attributes come from the plan (the developer asked for them in chat). As the plan decided, if `greeting.txt` is missing the request fails; there is no fallback.
- Left open on purpose: review finding F-acc22b67 says the `id`/`class` attributes go beyond the story. They do, but the developer asked for them in chat and approved them in the plan, so removing them is not the build's call. The person who merges should confirm they want them (see the Log).
- Checked here: `pytest`, 179 passed; the page served and fetched with curl. `.factory/start.sh` itself was not run.

## Log

- Built in the turn's virtualenv: `pip install -e ".[test]"`, the gate in `.factory/testing.md`.
- Changes: `qa/qa_20261218_s1_web.py` gets `import pathlib`, `S3_GREETING_PATH`, a read in `render_page()` and the new `<p>`. Plus the new `qa/20261223-s3/greeting.txt` and the new test file. Nothing else changed. `tests/test_qa_20261218_s1_web.py` was not edited and still passes.
- `pytest`: 179 passed in 4.59s.
- `PORT=8765 python3 qa/qa_20261218_s1_web.py` + `curl localhost:8765/`: 200, and the page shows the new line under the existing paragraph.
- Not verified: `.factory/start.sh` was not run. It starts the server the same way, on :8000.

## Round 2: factory findings

- F-acc22b67 (note): the new `<p>` carries `id="s3-line" class="qa-line"`, which the story does not ask for. Left open, no code change. The plan's Decisions and Departures sections record that the developer asked for exactly these attributes, in this order, in chat. The approved plan is not the build's to overrule, and these attributes don't contradict the story: the visible line is the same with or without them. If the merger doesn't want them, drop them in `qa/qa_20261218_s1_web.py:27` and in `S3_LINE` and the temp-file assertion in `tests/test_qa_20261223_s3_greeting.py`.
