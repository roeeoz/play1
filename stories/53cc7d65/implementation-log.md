## Summary

- `play1`: new `qa/20261223b-s3/serve.py`, a page served by a standard-library-only server on 127.0.0.1. It reads `PORT` (default 8023). `/` serves the heading "QA-20261223B-S3 shop hours", the line "Open 9 to 18" and the title "Shop hours", on a light yellow background, with the heading in dark green. Any other path answers 404 with the plain-text body `No such page`.
- `play1`: new `tests/test_qa_20261223b_s3_web.py`. It starts `serve.py` as a subprocess on a free port and checks the title, the heading, the line and the 404 with its body.
- **Departs from the story and the plan:** the line reads "Open 9 to 18", not "Open 9 to 17". The page background is also light yellow, and the heading is dark green. The developer asked for both in the story chat, and the test checks both.
- No other file changed, and `.factory/start.sh` is untouched, as the story asks.
- A query string is ignored when matching `/`, so `/?a=1` serves the page. The story does not say how to treat one; the plan made this choice.
- Tests added after the factory's checks: `main()` binds `("127.0.0.1", PORT)`, with 8023 when `PORT` is unset, and `/?x=1` serves the page.
- **Gate finding PLAY-G1 is left open on purpose. A person should decide it.** The `play1.claims-dev:repo-gate` rule 1 wants Python source under `src/`. The story names `qa/20261223b-s3/serve.py` as the file, and the project's Start script already runs the page from that path, so moving it would break both the story and the preview. Either the gate gets an exception for `qa/`, or the story is changed to a `src/` path together with the Start script.
- Checked in a browser with Playwright Chromium (the pod's `playwright`, `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`). Screenshots of `/` and `/nope` are kept on the story.
- **The preview check was not done.** Nothing answered on :8023 in this pod. The preview runs from the project's Start script in Settings, which is outside the repository, and this build could not open it.

## Build notes

- Followed the plan as written, with no departures.
- Environment: the turn's virtualenv, `pip install -q -e ".[test]"` (the `local-test-gate` in `.factory/testing.md`).
- `pytest -q`: the whole suite passed, the new tests included (2 tests).
- Manual check: ran `PORT=18023 python3 qa/20261223b-s3/serve.py`. `curl /` returned the HTML with the title, the heading and the line. `curl -w ' %{http_code}' /x` printed `No such page 404`. `/?a=1` answered 200. `ss` showed the server listening on 127.0.0.1:18023 only.
- `curl localhost:8023/` in the pod: nothing answers, so the preview check was not done (see the Summary).

## Turn 2: the factory's findings

- F-7531591d: added `test_main_binds_localhost_on_port_env_default_8023`. It loads `serve.py` with importlib, swaps `HTTPServer` for a fake that records its address, and calls `main()` with `PORT=8123` and with `PORT` unset. This is the same pattern as `tests/test_qa_20261218_s1_web.py`.
- F-938153e6: added `test_query_string_on_root_serves_the_page`. A GET of `/?x=1` returns 200 with the heading.
- Mutation checks: each test failed on its own mutation of `serve.py`. The mutations were binding to `""`, a default of `"8000"`, and dropping the query-string split. Every test passed again once `serve.py` was restored.
- `pytest -q`: the whole suite passed (the new file has 4 tests).
- PLAY-G1 (gate: source outside `src/`): **not changed**, because the story names `qa/20261223b-s3/serve.py` and says the Start script already runs the page from there. Moving it would go against the story and break the preview. The story stands over the gate here. Whoever reviews should decide between a gate exception and a change to the story and the Start script.

## Turn 3: PLAY-G1 again

- The gate raised PLAY-G1 again. Its note now offers a second way to close it: "or have a person confirm a qa/ exception to the rule".
- **No code change.** The story names `qa/20261223b-s3/serve.py`, and the project's Start script runs the page from that path. Moving it under `src/` would go against the story and break the preview. A person has to decide: either confirm the `qa/` exception, or change the story and the Start script to a `src/` path, which a later turn can then make.

## Turn 4: "Open 9 to 18"

- The developer asked in the story chat for the line to read "Open 9 to 18", with the test updated to match. This departs from the story and the plan, which say "Open 9 to 17".
- Changed `LINE` in `qa/20261223b-s3/serve.py` and the assertion in `tests/test_qa_20261223b_s3_web.py` (commit `6a35be9`).
- `pytest -q`: the whole suite passed (the new file has 4 tests). Manual run on `PORT=18023`: `curl /` shows `<h1>QA-20261223B-S3 shop hours</h1>` and `<p>Open 9 to 18</p>`.
- No screenshot: the pod had no browser. Turn 5 has the follow-up.
- This turn's log edits were not kept when the turn ended. Turn 6 wrote them again.

## Turn 5: screenshot with Playwright and Chromium

- The developer asked for the screenshot with Playwright and Chromium, installed outside the repository, or to skip it if they cannot be installed.
- `pip install playwright` into a temporary virtualenv under `/var/tmp` succeeded. `playwright install chromium` failed: Playwright's bundled Node driver needs the system library `libatomic.so.1`, which the pod does not have. Adding it needs a system package, so per the developer's fallback the screenshot was skipped. The temporary directory was removed, and nothing from it was committed.
- The "Open 9 to 18" change is committed (turn 4). `pytest -q`: the whole suite passed again.
- **Not verified in a browser:** the page was checked with curl only.

## Turn 6: the factory's findings

- F-3450c410: the Summary now says "Open 9 to 18" and records the departure from the story and the plan, made at the developer's request. The Turn 4 section is written again.
- PLAY-G1: **still left open**, for the same reason as turns 2 and 3. The story names `qa/20261223b-s3/serve.py`, and the project's Start script runs the page from there. A person has to confirm a `qa/` exception to the gate, or change the story and the Start script to a `src/` path.

## Turn 7: PLAY-G1 again

- The gate raised PLAY-G1 again with the same rule. Its note now says the finding can also close if "a person waive[s] the rule for qa/ throwaway pages".
- **No code change.** The story names `qa/20261223b-s3/serve.py`, and the project's Start script runs the page from that path. Moving the file is not this build's call. The person who merges decides whether to waive the rule for `qa/`, or to change the story and the Start script to a `src/` path.

## Turn 8: light yellow background and screenshots

- The developer asked for a light yellow page background, and for screenshots of `/` and `/nope` taken with the pod's `playwright` (`PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`).
- `qa/20261223b-s3/serve.py`: `render_page()` adds `<style>body { background-color: lightyellow; }</style>` to the head. This departs from the plan, at the developer's request. The 404 stays plain text, so `/nope` keeps a white background.
- `tests/test_qa_20261223b_s3_web.py`: the `/` test also checks for `background-color: lightyellow`.
- `pytest -q`: the whole suite passed.
- Ran the server on `PORT=18023` and used `playwright screenshot` to save `shop-hours-page-light-yellow.png` and `nope-404-no-such-page.png` in the story's screenshot folder, not in the repository. In the first, the heading and "Open 9 to 18" sit on a light yellow background. The second shows "No such page", and curl confirmed the 404 status.

## Turn 9: PLAY-G1 again

- The gate raised PLAY-G1 again, with the same rule and no new information. **No code change.** The story names `qa/20261223b-s3/serve.py`, and the project's Start script runs the page from that path. Whether to waive the rule for `qa/`, or to change the story and the Start script to a `src/` path, is for the person who merges to decide.

## Turn 10: dark green heading

- The developer asked for a dark green heading.
- `qa/20261223b-s3/serve.py`: the page's `<style>` adds `h1 { color: darkgreen; }`. This departs from the plan, at the developer's request.
- `tests/test_qa_20261223b_s3_web.py`: the `/` test also checks for `h1 { color: darkgreen; }`.
- `pytest -q`: the whole suite passed. A Playwright screenshot of `/`, `shop-hours-dark-green-heading.png`, shows the heading in dark green on the light yellow background.
- PLAY-G1 is still open, as in turn 9.

## Turn 11: PLAY-G1 again

- The gate raised PLAY-G1 again, with the same rule and no new information. **No code change.** The story names `qa/20261223b-s3/serve.py`, and the project's Start script runs the page from that path. Whether to waive the rule for `qa/`, or to change the story and the Start script to a `src/` path, is for the person who merges to decide.
