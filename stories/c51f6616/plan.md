# Plan — QA-20261218-S1: a tiny greeting web page in `qa/`

## Context

The story asks for `qa/qa_20261218_s1_web.py`, a minimal Python standard-library
HTTP server. It serves one HTML page saying `Hello from QA-20261218-S1` on the port
in the `PORT` environment variable (default `8000`). The story also asks for a unit test
of the function that renders the page. Acceptance: (1) `GET /` returns 200 with the
greeting; (2) the test passes. Change no other file.

Repo facts checked in the checkout (`roeeoz/play1`, branch
`halo/feat/c51f6616-20261218-115434`, target `main`):

- The CI gate is `pip install -e ".[test]"` then `pytest`. Sources: `.factory/testing.md`
  and the `test` job in `.github/workflows/ci.yml`, on Python 3.12.
- `pyproject.toml` sets `[tool.pytest.ini_options] testpaths = ["tests"]`, so a bare
  `pytest` only collects tests under `tests/`.
- `qa/` is not a Python package and holds no tests. Earlier QA stories kept their
  artefact in `qa/` and their test in `tests/`. For example, `tests/test_qa_20261203_s1.py`
  tests `qa/qa-20261203-s1.sh`, finding it through
  `REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent`.

## Departure from the story: one extra test file

The plan adds **two** new files:

- `qa/qa_20261218_s1_web.py`
- `tests/test_qa_20261218_s1_web.py`

It modifies no existing file. "Change no other file" is read as "touch no existing
file". The test sits in `tests/` so that the repository's own gate (`pytest` in CI) runs
it on the merge request, the same way earlier QA stories did.

The alternative is to put the test inside `qa/qa_20261218_s1_web.py` itself and run it by
hand with `pytest qa/qa_20261218_s1_web.py`. That keeps the change to one file, but CI
would never run the test. This is put to the developer. If they pick the alternative, the
same test functions move into the module and no `tests/` file is added.

The plan folder `stories/c51f6616/` (`plan.md`, and `implementation-log.md` after the build)
also appears on the branch. The platform writes it there and the story does not ask for
it. The build adds nothing else outside the two files above.

## Files

### New: `qa/qa_20261218_s1_web.py` (standard library only, kept minimal)

- `GREETING = "Hello from QA-20261218-S1"`.
- `render_page() -> str`: returns a small, complete HTML5 document containing:
  - `<!DOCTYPE html>`
  - `<meta charset="utf-8">`
  - `<title>QA-20261218-S1</title>`
  - `<h1>Hello from QA-20261218-S1</h1>`
- `Handler(http.server.BaseHTTPRequestHandler)` with `do_GET`:
  - Path `/`: send 200 with `Content-Type: text/html; charset=utf-8`, a `Content-Length`
    header, and `render_page()` encoded as UTF-8.
  - Any other path: `self.send_error(404)`. This is a single line, and it keeps the
    server to "one page".
- `main()`:
  - `port = int(os.environ.get("PORT", "8000"))`. An invalid value fails with Python's
    own `ValueError`, and there is no other special handling.
  - `with http.server.HTTPServer(("", port), Handler) as server: server.serve_forever()`.
  - `""` binds all interfaces. This is the standard-library default, the same as
    `python -m http.server`, and it lets the page be reached when the server runs in a
    container. If the developer wants it reachable only from the local machine, use
    `"127.0.0.1"` instead.
- `if __name__ == "__main__": main()`. Run it with `python qa/qa_20261218_s1_web.py`.

### New: `tests/test_qa_20261218_s1_web.py`

The test covers the render function only, as the story asks.

- Load the module by file path:
  `importlib.util.spec_from_file_location("qa_20261218_s1_web", REPO_ROOT / "qa" / "qa_20261218_s1_web.py")`.
  `REPO_ROOT` follows the existing QA tests. Loading this way needs no `qa/__init__.py`
  and no `conftest.py`.
- Test 1: `render_page()` contains `Hello from QA-20261218-S1`.
- Test 2: `render_page()` is an HTML document. It starts with `<!DOCTYPE html>` and
  contains `</html>`.
- No socket or thread in the test. Acceptance (1) is checked by hand (Verification,
  step 2).

## Verification

1. **Acceptance (2):** run `pip install -e ".[test]" && pytest` from the repo root. The
   whole suite passes, including the new file. `pytest tests/test_qa_20261218_s1_web.py`
   shows the new tests passing.
2. **Acceptance (1), by hand:**
   - Start the server: `PORT=8123 python qa/qa_20261218_s1_web.py &`.
   - `curl -i http://127.0.0.1:8123/` shows status 200, `Content-Type: text/html` and the
     greeting.
   - `curl -i http://127.0.0.1:8123/x` shows 404.
   - Stop the server.
   - Repeat once without `PORT` and check it answers on port 8000.
   - Record the output in `implementation-log.md`.
3. **Scope:** `git diff --stat main...HEAD` lists only:
   - the two new files;
   - the platform's plan folder `stories/c51f6616/`.

   No existing file is modified.
