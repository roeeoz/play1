# Implementation log — QA-20261218-S1: a tiny greeting web page in `qa/`

## What changed

This change adds three new files. No existing file is modified.

| File | What |
|---|---|
| `qa/qa_20261218_s1_web.py` | Standard-library HTTP server. `render_page()` returns a small HTML5 page with `<h1>Hello from QA-20261218-S1</h1>`. `Handler.do_GET` serves it with 200, `text/html; charset=utf-8` and `Content-Length` for any GET path, `/` included. `main()` listens on `$PORT` (default `8000`) on all interfaces. |
| `tests/test_qa_20261218_s1_web.py` | Unit test of `render_page()`, plus a test of acceptance (1): it serves `Handler` on an ephemeral port and checks that `GET /` returns 200, `text/html`, a correct `Content-Length` and the greeting. It loads the module by file path, so `qa/` needs no `__init__.py` and no `conftest.py` is added. |
| `.factory/start.sh` | Preview start script. It installs the repo into its own git-ignored `.venv`, then starts the guestbook API on `localhost:5000` and the greeting page on `localhost:8000` in the background. It waits for each one to answer, then exits 0. Round 1 rewrote it; see below. |

## Departures from the story (decided in the plan, approved)

- **The test is in `tests/`, not in `qa/`.** The story says "change no other file". The plan reads that as "modify no existing file". `pytest` only collects tests from `testpaths = ["tests"]`, so a test kept anywhere else would never run in CI.
- **`.factory/start.sh` is not part of the story.** The developer asked for it in the Halo chat, and the plan includes it.

Round 1 departs from the plan's `start.sh` design; see below.

## What I ran (Python 3.12.15, in the turn's virtualenv, after `pip install -e ".[test]"`)

- `pytest`: **175 passed**. `pytest tests/test_qa_20261218_s1_web.py`: **1 passed**. The repo configures no linter or formatter (see `.factory/testing.md`).
- **Acceptance (1).**
  - With `PORT=8123 python3 qa/qa_20261218_s1_web.py`, `curl -i http://127.0.0.1:8123/` returned `HTTP/1.0 200 OK`, `Content-Type: text/html; charset=utf-8`, `Content-Length: 159`, and a body containing `<h1>Hello from QA-20261218-S1</h1>`.
  - With `PORT` unset, `GET http://127.0.0.1:8000/` returned 200.
- **Start script.** I ran it twice with `setsid`: once as `bash play1-79db628f23/.factory/start.sh` from `/workspace`, and once as `bash .factory/start.sh` from the repo root.
  - Both times, `GET :5000/api/guestbook/entries` returned 200 with `[]`, and `GET :8000/` returned 200 with the greeting.
  - After I sent TERM to the script, it had exited within 250 ms, and both ports refused connections (curl `000`). No `qa_20261218_s1_web` or `flask` process remained, and the build shell kept running.
- **One server dying.** With the script running, I killed the greeting server. The script then stopped the guestbook as well and exited.
- **Scope.** `git diff --stat main...HEAD` lists the three files above plus the plan folder (`plan.md`, `approval.json`).

## Not verified here

- The hosted preview was not tested. I proved the script only inside the pod, and could not check which port the hosted preview shows.
  - The project keeps the **default** Start script line, as the developer decided. The plan assumes that line runs each repository's `.factory/start.sh`. Nothing in this repo records that.
  - Since round 1 neither server reads `$PORT`: the guestbook is on 5000 and the greeting on 8000. If the preview only opens a port it chooses, it may show neither. This open point from the plan is still open.
- The first start (and any start after `pyproject.toml` changes) runs `pip install -e .`, so it needs the package index to be reachable.

## Note for whoever continues

A first build turn did this work but did not commit it, so the work was discarded. This turn redid it and committed it right away (`feat(c51f6616): …`).

## Round 1 — the factory's findings

### Fixed

- **F-dcc0df90 (blocker), F-e63b0227, F-266ea200: `start.sh` rewritten to the preview start-script contract (`dev-toolkit:preview-setup`).** This departs from the plan's script, which was wrong for how a preview runs it. The plan's script:
  - installed into the pod's read-only Python;
  - blocked in the foreground and killed its servers on exit;
  - started duplicates on a second run;
  - tied the guestbook's port to `$PORT`.

  The new script:
  - **Installs into its own environment.** It creates `.venv` in the checkout (git-ignored, `.gitignore:153`) and runs `.venv/bin/python -m pip install -e .`. It skips the install while `.venv/.installed` is newer than `pyproject.toml`, and runs both servers with `.venv/bin/python`.
  - **Runs both servers in the background.** Each start is followed by `wait_for` on its URL, which fails if the server exits or does not answer within 90 s. No trap kills them.
  - **Is idempotent.** It skips a server that already answers.
  - **Uses fixed ports.** The guestbook runs on `127.0.0.1:5000`, the README's port; it no longer reads `$PORT`, so it cannot collide with 8000, and its write API is no longer exposed on every interface. The greeting runs on 8000.
  - **Leaves the greeting page's bind address unchanged.** It still binds all interfaces, because the story's module (`""`, as the plan specifies) has only `PORT` as a setting. That page is read-only.
- **F-87f8448b: added `test_get_root_returns_200_with_greeting`.** It tests acceptance (1) over real HTTP.

### Left open for the person who merges

- **PLAY-G1 (layout gate, Python source outside `src/`): not changed.** The story itself names the path, "Add `qa/qa_20261218_s1_web.py`", and the approved plan keeps it there. Moving the file under `src/` would break the story's explicit requirement. The gate says it cannot grant an exemption, so a person has to decide one of two things:
  - exempt this story from the gate's rule 1;
  - have the file moved, for example to `src/testbed_utils/`, which goes against the story.

  I did not suppress the gate or weaken its check.
- **F-93de969d (`.factory/start.sh` is outside the story's "change no other file"): kept.** The developer asked for it in the Halo chat, and the approved plan lists it as a departure (plan § "Scope and departures"). Whether it ships in this merge request or a separate one is for the person who merges. Removing it would undo an approved decision.

### Round 1 verification

- **Tests:** `pytest` gave 176 passed. `tests/test_qa_20261218_s1_web.py` gave 2 passed.
- **Start script.** I ran the default Start line as a preview does: `for s in */.factory/start.sh; do if [ -f "$s" ]; then bash "$s"; fi; done`, from `/workspace`, with `VIRTUAL_ENV` unset and the turn's virtualenv removed from `PATH`, so `python3` was `/opt/venv/bin/python3`.
  - **From nothing running (no `.venv`):** exit 0 in 8 s. `:5000/api/guestbook/entries` returned 200 and `:8000/` returned 200 with the greeting. One process per server.
  - **Second run:** exit 0 in 0 s. It installed and started nothing, and the same two PIDs were running.
  - **After stopping both servers:** exit 0 in 2 s, with no reinstall. Both servers answered again.
  - **Screenshot:** `playwright screenshot http://localhost:8000/` rendered the heading "Hello from QA-20261218-S1". The image is kept outside the checkout.
  - I stopped every server I started afterwards.
- **Still not verified:** what the hosted preview exposes. Only localhost was checked here, and the plan's open question (does the preview open port 8000?) is still unanswered.

## Round 2 — the factory's findings

- **F-372afe5f: fixed.** Added `test_main_listens_on_port_env_default_8000`. It replaces `http.server.HTTPServer` with a fake that records its arguments. It then checks that `main()` binds `("", 8123)` with `PORT=8123`, and `("", 8000)` with `PORT` unset.
  - `pytest` gave 177 passed. The story's test file gave 3 passed.
  - To check that the test can fail, I changed the module's default to 8001. The new test then failed, and I restored the module.
- **PLAY-G1 and F-93de969d: still open, for the same reasons as in round 1 (see above).**
  - The story requires the path `qa/qa_20261218_s1_web.py`. Only a person can waive the layout gate's rule 1 or decide to move the file against the story.
  - `.factory/start.sh` was asked for in chat and approved in the plan. Whether it belongs in this merge request is for the person who merges.

## Change requested in the story chat

- **Request:** add a short line under the heading, a `<p>` saying "Served from the story preview", and keep the test in step.
- **Page:** `render_page()` now emits `<p>Served from the story preview</p>` right after the `<h1>`.
- **Tests:**
  - New `test_render_page_has_preview_line_under_heading` checks that the `<p>` comes directly after the heading.
  - The HTTP test of `GET /` now also checks the line.
- **Ran:** `pytest` gave 178 passed; the story's test file gave 4 passed.
  - With `PORT=8124`, `GET /` returned 200, with the `<p>` under the `<h1>`.
- **Still open:** PLAY-G1 and F-93de969d, as described above.

## Round 3 — the factory's findings (no code change)

All three open findings ask a person to decide. None is a defect I could fix without overriding the story, the approved plan or the developer's chat request, so I left them as they are.

- **F-8399d2e1 (the "Served from the story preview" line): kept.**
  - The developer asked for this exact line in the Halo story chat while the merge request waited on review ("Please add one short line under the heading: a `<p>` that says 'Served from the story preview'. Keep the test in step."). That request changes what was approved, so it stands, even though `plan.md` predates it.
  - The reviewer notes that the text is not accurate when the module runs on its own, outside the preview. I kept the wording as the developer gave it.
  - The person who merges can confirm the line or ask to reword or drop it.
- **PLAY-G1 (layout gate): still open.**
  - The story names the path `qa/qa_20261218_s1_web.py`, so moving the file under `src/` would break the story.
  - A person decides one of two things: waive rule 1 for this merge request, or move the file against the story. Neither the gate nor this session can grant the waiver.
  - I did not suppress the gate or weaken its check.
- **F-93de969d (`.factory/start.sh` is outside the story): kept.**
  - The developer asked for it in chat, and the approved plan records it as a departure.
  - Whoever merges decides whether it belongs in this merge request or in a story of its own.
