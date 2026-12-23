## Summary

- `play1`: new `qa/20261223b-s3/serve.py`, a page served by a standard-library-only server on 127.0.0.1. It reads `PORT` (default 8023). `/` serves the heading "QA-20261223B-S3 shop hours", the line "Open 9 to 17" and the title "Shop hours". Any other path answers 404 with the plain-text body `No such page`.
- `play1`: new `tests/test_qa_20261223b_s3_web.py`. It starts `serve.py` as a subprocess on a free port and checks the title, the heading, the line and the 404 with its body.
- No other file changed, and `.factory/start.sh` is untouched, as the story asks.
- A query string is ignored when matching `/`, so `/?a=1` serves the page. The story does not say how to treat one; the plan made this choice.
- Tests added after the factory's checks: `main()` binds `("127.0.0.1", PORT)`, with 8023 when `PORT` is unset, and `/?x=1` serves the page.
- **Gate finding PLAY-G1 is left open on purpose. A person should decide it.** The `play1.claims-dev:repo-gate` rule 1 wants Python source under `src/`. The story names `qa/20261223b-s3/serve.py` as the file, and the project's Start script already runs the page from that path, so moving it would break both the story and the preview. Either the gate gets an exception for `qa/`, or the story is changed to a `src/` path together with the Start script.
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
