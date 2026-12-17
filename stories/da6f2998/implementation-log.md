# Implementation log — da6f2998: Node web app with a single Hello World page

## What was done
- Added `web-hello/package.json` (`private`, `type: module`, `start: node server.js`).
- Added `web-hello/server.js`: a `node:http` server that answers every request with 200
  `text/html; charset=utf-8` and a minimal page (`<title>Hello World</title>`, `<h1>Hello, World!</h1>`).
  Listens on `PORT` (default 3000).
- Node built-ins only: no dependencies, no install, no lockfile.

Built as the plan says. As the plan states on purpose ("go quick", not to be merged):
no automated test and no CI change.

## Verification
- `node --check web-hello/server.js`: OK.
- From `web-hello/`: `PORT=3123 npm start`, then `curl -i localhost:3123/` returned `HTTP/1.1 200 OK`,
  `Content-Type: text/html; charset=utf-8` and the Hello World HTML. Server log: `Listening on http://localhost:3123`.
  Server stopped afterwards; a second curl confirmed nothing was listening.

## How to run
```
cd web-hello && npm start   # http://localhost:3000
```

## Preview start script (follow-up request in the story chat)
Asked in the Halo story chat: set up the preview, with a `.factory/start.sh` per repository.

- Added `.factory/start.sh`. It starts both runnable services of the repo, each in the background, waits until it answers, and does not start one that already answers:
  - **web-hello** (this story): `PORT=3000 npm start` in `web-hello/` → `http://localhost:3000/`. It has no dependencies, so nothing is installed.
  - **guestbook** (existing Flask API, port 5000 as in the README): it builds a `.venv` (git-ignored) with `pip install -e .` and reinstalls only when `pyproject.toml` is newer than `.venv/.installed`. It runs `.venv/bin/flask --app guestbook.app:create_app run --host localhost --port 5000 --reload` and is ready once `GET /api/guestbook/entries` answers. SQLite goes to `instance/` (git-ignored).
- No required environment variables (`GUESTBOOK_DB_PATH` is optional). No application code changed. The repo has no `.factory/runbook.md`, so none was added.

### Proof (Start script line run from `/workspace` without the turn's virtualenv)
1. From nothing running: exit 0 in 11 s (this includes creating the venv). `:3000` and `:5000/api/guestbook/entries` both returned 200. Playwright screenshots: the page shows "Hello, World!" and the guestbook API shows `[]`.
2. Second run: exit 0 in 0.06 s. Same process ids before and after, nothing started twice.
3. After stopping every service: exit 0 in 2 s, the install was skipped, and both ports returned 200.
Every process was stopped at the end of the turn.

Not checked: the browser console. The Playwright screenshot CLI does not report console messages. The hello page has no scripts, and the guestbook route returns JSON.

## Check findings, round 1
- **F-f0840957 / SA-DEBUG-start.sh-1 (flask `--debug`), fixed.** `.factory/start.sh` now runs the guestbook with `--reload`, not `--debug`. That keeps hot reload but does not turn on Werkzeug's interactive debugger, its `/console`, or the PIN printed to the preview log. A comment in the script says why. Proved again with the Start script line: the log shows `Debug mode: off` and no PIN, `GET /console` returns 404, and `:3000` and `/api/guestbook/entries` return 200. The second run took 0.02 s with the same process ids, and the run after a full stop came back in 2 s. Nothing was left running.
- **F-85bf03e0 (start.sh is beyond the story and plan), recorded, not removed.** The developer asked for this file in the Halo story chat after the build ("Set up the preview for this project. Write each repository's start script (.factory/start.sh) so the system starts in the workspace"). That is why it is in this MR, beyond the story and `plan.md`. It also starts the existing guestbook API because the request was for the project's system, and the guestbook is the repo's other runnable service. On a fresh preview this costs a `.venv` and `pip install -e .`, about 10 s. Whoever merges can keep `.factory/start.sh` or drop it on its own; nothing else depends on it.

## Check findings, round 2
- **F-85bf03e0 (start.sh is beyond the story and plan), left open on purpose.** The file is in this MR because the developer asked for it directly in the Halo story chat. Removing it would undo that request, so it stays. The finding asks only that whoever merges knows the file is beyond the approved scope. That is recorded here and under round 1, and the file can be kept or dropped on its own without affecting `web-hello/`.
