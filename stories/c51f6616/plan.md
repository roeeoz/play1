# Plan — QA-20261218-S1: a tiny greeting web page in `qa/`, plus the project's preview start script

## Context

The story asks for `qa/qa_20261218_s1_web.py`, a minimal Python standard-library
HTTP server. It serves one HTML page saying `Hello from QA-20261218-S1` on the port
in the `PORT` environment variable (default `8000`). The story also asks for a unit test
of the function that renders the page. Acceptance: (1) `GET /` returns 200 with the
greeting; (2) the test passes. Change no other file.

In the Halo chat, the developer also asked for the preview:

- write each repository's start script, `.factory/start.sh`, so the system starts in the workspace;
- prove that it starts;
- report the Start script line to save in Settings → Environment.

The developer then settled two points:

- `.factory/start.sh` also starts this story's greeting page, on its own port, beside the guestbook, so the
  preview shows the greeting.
- The project stays on the **default** Start script line. There is no custom line to save.

Facts checked in the workspace:

- **Repositories.** `/workspace` holds exactly one repository checkout, `play1-79db628f23` (`roeeoz/play1`),
  on branch `halo/feat/c51f6616-20261218-115434`, with target branch `main`.
- **CI gate.** `pip install -e ".[test]"` then `pytest`. Sources: `.factory/testing.md` and
  `.github/workflows/ci.yml`, on Python 3.12.
- **Test collection.** `pyproject.toml` sets `testpaths = ["tests"]`, so `pytest` collects only tests under `tests/`.
- **Test precedent.** Earlier QA stories kept the artefact in `qa/` and the test in `tests/`.
  An example is `tests/test_qa_20261203_s1.py`, which finds the artefact through
  `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`.
- **The project's system.** It is the Flask guestbook JSON API in `src/guestbook/app.py`, described in
  README § "Guestbook API":
  - Its console entry point, `main()`, calls `create_app().run()`, which serves only on
    `127.0.0.1:5000` and has no `PORT` handling.
  - `create_app()` is a normal Flask app factory, so the Flask CLI can serve it on any host and port
    without changing the code.
  - Its database defaults to `instance/guestbook.sqlite3`, and `instance/` is git-ignored.
  - It has no route at `/`; its routes are under `/api/guestbook/entries`.
- **Install.** Flask is not installed in the pod. There is no lockfile, so the repository's documented install
  is `pip install -e .` from `pyproject.toml`, which declares `flask>=3`.
- **Existing scripts.** The repo has no `.factory/start.sh` yet.

## Scope and departures from the story

On the branch, the build adds three new files and modifies no existing file:

| File | Why |
|---|---|
| `qa/qa_20261218_s1_web.py` | The story. |
| `tests/test_qa_20261218_s1_web.py` | The story's unit test. **Departure:** "Change no other file" is read as "modify no existing file". The test goes in `tests/`, following the earlier QA stories, so that the CI gate runs it. If the test lived inside the `qa/` module, CI would never collect it. |
| `.factory/start.sh` | **Not in the story.** The developer asked for it in chat. |

The plan folder `stories/c51f6616/` is the platform's story record and is not part of the change:

- `plan.md` is written by the platform.
- `implementation-log.md` is the log the build keeps there, as the platform's process defines.

## Files

### New: `qa/qa_20261218_s1_web.py` (standard library only, minimal)

- `GREETING = "Hello from QA-20261218-S1"`.
- `render_page() -> str` returns a small HTML5 document with:
  - `<!DOCTYPE html>`;
  - `<meta charset="utf-8">`;
  - `<title>QA-20261218-S1</title>`;
  - `<h1>Hello from QA-20261218-S1</h1>`.
- `Handler(http.server.BaseHTTPRequestHandler)`. Its `do_GET` sends 200 with:
  - `Content-Type: text/html; charset=utf-8`;
  - a `Content-Length` header;
  - `render_page()` encoded as UTF-8.

  Paths get no special handling: the server serves its one page for any GET, including `GET /`.
- `main()`:
  - `port = int(os.environ.get("PORT", "8000"))`;
  - `with http.server.HTTPServer(("", port), Handler) as server: server.serve_forever()`.

  `""` is the standard-library default and binds all interfaces, the same as `python -m http.server`.
- `if __name__ == "__main__": main()`.

### New: `tests/test_qa_20261218_s1_web.py`

- Load the module by file path with `importlib.util.spec_from_file_location`, giving
  `REPO_ROOT / "qa" / "qa_20261218_s1_web.py"`. This needs no `qa/__init__.py` and no `conftest.py`.
- One test: `"Hello from QA-20261218-S1" in render_page()`.

### New: `.factory/start.sh` (executable, LF line endings)

The script starts two servers side by side:

- the project's system, the guestbook API;
- this story's greeting page, on its own fixed port, 8000.

```bash
#!/usr/bin/env bash
# Preview start for play1:
#   - guestbook API on $PORT (default 5000)
#   - QA-20261218-S1 greeting page on port 8000
set -euo pipefail
cd "$(dirname "$0")/.."                 # repo root, whatever the caller's directory
python3 -m pip install -q -e .          # the repo's documented install (pyproject.toml)

pids=()
stop() {                                # stop only this script's own two servers
  trap - EXIT INT TERM
  kill "${pids[@]}" 2>/dev/null || true
  wait 2>/dev/null || true
}
trap stop EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

PORT=8000 python3 qa/qa_20261218_s1_web.py & pids+=("$!")
python3 -m flask --app 'guestbook.app:create_app()' run --host 0.0.0.0 --port "${PORT:-5000}" & pids+=("$!")
wait -n                                 # returns as soon as either server stops; set -e then exits → stop
```

- **Ports.**
  - The guestbook keeps `$PORT` (default 5000, the port the README documents).
  - The greeting page always runs on 8000, the story's default port. `PORT=8000` is set for that one command
    only, so the story's module stays unchanged.
  - There is no extra configuration variable.
- **Shutdown.** The script runs in the foreground and records its two server PIDs.
  - It stops when either server exits, or on `TERM` or Ctrl-C.
  - Either way, the `EXIT` trap kills **only those two PIDs**.
  - It does not use `kill 0`, so it never signals the supervisor or the caller's shell.
  - `flask run` without debug runs without the reloader, so each PID is the whole server.
- **Guestbook launch, checked in the code.**
  - `create_app(db_path: str | None = None)` in `src/guestbook/app.py` has no required argument.
  - Its database path falls back to `GUESTBOOK_DB_PATH`, then `instance/guestbook.sqlite3` relative to the
    working directory. The script `cd`s to the repo root, and `init_db` creates the folder.
- **Workspace side effects.** `pip install -e .` needs the package index on each start, which is
  the repo's documented install. Its artefacts are git-ignored, so they never reach the diff:
  - `*.egg-info/` (`.gitignore:24`);
  - `build/` (`.gitignore:11`);
  - `instance/` (`.gitignore:65`).
- **Bind address.** Both servers bind all interfaces (`0.0.0.0` / `""`).
- **Preview URLs.**
  - Greeting: `http://<host>:8000/`.
  - Guestbook: `http://<host>:5000/api/guestbook/entries`. The guestbook has no route at `/`.
- **Start script line.** The project keeps the **default** Start script line, as the developer ruled. Nothing
  is saved in Settings → Environment.
  - **Assumption, stated plainly:** the default line runs each repository's `.factory/start.sh`. Its exact text is
    not recorded in this repository.
  - The script works from any directory, run as `bash .factory/start.sh` or `./.factory/start.sh`.
- **Open point (asked of the developer):** does the default preview show port 8000? If the preview only
  shows the port it passes in `$PORT`, it will show the guestbook, not the greeting. Nothing in the repository
  says which ports the preview exposes.

## Verification

1. **Acceptance (2).** From the repo root, run `pip install -e ".[test]" && pytest`.
   - The whole suite passes.
   - `pytest tests/test_qa_20261218_s1_web.py` passes.
2. **Acceptance (1), by hand.**
   - Run `PORT=8123 python3 qa/qa_20261218_s1_web.py &`.
   - `curl -i http://127.0.0.1:8123/` shows 200, `text/html` and the greeting.
   - Stop the server.
   - Repeat once without `PORT`, on port 8000.
3. **The start script starts both servers.** Run the script in its own process group, so the test cannot touch
   the build's shell. Do this twice:
   - from `/workspace`: `setsid bash play1-79db628f23/.factory/start.sh &`;
   - from the repo root: `setsid bash .factory/start.sh &`.

   Each time:
   - Poll for up to about 30 s until both servers answer:
     - `curl -fsS http://127.0.0.1:5000/api/guestbook/entries` returns 200 and a JSON array;
     - `curl -fsS http://127.0.0.1:8000/` returns 200 and `Hello from QA-20261218-S1`.
   - Send `TERM` to the script's PID.
   - Confirm that ports 5000 and 8000 are free afterwards: `curl` fails on both.
   - Confirm that the build's shell is still running.

   If the install fails or `python3` is missing, end with `environment: <what is missing>`.
4. **Report.**
   - Record the commands and their output in `implementation-log.md`.
   - The final reply gives:
     - the proof from step 3;
     - the two URLs;
     - that the default Start script line is kept, with the assumption above stated;
     - that this proves the script inside the pod, not what the hosted preview displays.
5. **Scope.** `git diff --stat main...HEAD` lists only the three new files and the plan folder
   `stories/c51f6616/`. No existing file is modified.
