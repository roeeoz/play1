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

The script starts the project's system, the guestbook API. It does not depend on this story's files.

```bash
#!/usr/bin/env bash
# Preview start: install play1 and serve the guestbook API on $PORT (default 5000).
set -euo pipefail
cd "$(dirname "$0")/.."                 # repo root, whatever the caller's directory
python3 -m pip install -q -e .          # the repo's documented install (pyproject.toml)
exec python3 -m flask --app 'guestbook.app:create_app()' run --host 0.0.0.0 --port "${PORT:-5000}"
```

- **Foreground process.** `exec` hands the process to the server, so stopping the script stops the server.
- **Port.** The default is 5000, the port the README documents. `$PORT` overrides it.
- **Bind address.** The server binds `0.0.0.0` so the preview can reach it from outside the process.
- **What the preview shows.** It is a JSON API, so `/` returns 404. The page to open is `/api/guestbook/entries`.
- **Start script line for Settings → Environment:**
  `for s in /workspace/*/.factory/start.sh; do bash "$s" & done; wait`
  - The line starts every repository's start script, so it covers "each repository".
  - It does not depend on the hashed checkout folder name.
  - Today the workspace has one repository, so the line runs exactly one script.

## Verification

1. **Acceptance (2).** Run `pip install -e ".[test]" && pytest` from the repo root.
   - The whole suite must pass.
   - `pytest tests/test_qa_20261218_s1_web.py` must pass.
2. **Acceptance (1), by hand.**
   - Run `PORT=8123 python3 qa/qa_20261218_s1_web.py &`.
   - `curl -i http://127.0.0.1:8123/` must show 200, `text/html` and the greeting.
   - Stop the server.
   - Repeat once without `PORT` on port 8000.
3. **The preview starts.** From `/workspace`, run the Start script line in the background.
   - Poll `curl -fsS http://127.0.0.1:5000/api/guestbook/entries` for up to about 30 s; it must return 200 with a JSON array.
   - Stop the processes.
   - Repeat with `PORT=8124` and check port 8124.
   - If the install fails or `python3` is missing, end with `environment: <what is missing>`.
4. **Report.** Record the commands and their output in `implementation-log.md`, and put the proof and the Start
   script line in the final reply.
5. **Scope.** `git diff --stat main...HEAD` must list only the three new files and the plan folder
   `stories/c51f6616/`. No existing file is modified.
