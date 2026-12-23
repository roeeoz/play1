# Plan — QA-20261223B-S3 A small web page

## Context
The story asks for a tiny shop-hours page, served by a Python script that uses
only the standard library, and a pytest test that starts that server on a free
port. The repo already has a similar page for QA-20261218-S1: the script is
`qa/qa_20261218_s1_web.py` and its test is `tests/test_qa_20261218_s1_web.py`.
This story copies that script's shape: a `render_page()` function, a
`BaseHTTPRequestHandler`, and a `main()` that reads `PORT`.

## The change (repo `play1`: two new files, nothing else touched)

### 1. `qa/20261223b-s3/serve.py` (new; the folder is new too)
- Uses only the standard library: `http.server` and `os`.
- Constants: `TITLE = "Shop hours"`, `HEADING = "QA-20261223B-S3 shop hours"` and `LINE = "Open 9 to 17"`.
- `render_page() -> str` returns a minimal HTML5 document with `lang="en"`, a
  utf-8 meta tag and `<title>{TITLE}</title>` in the head. The title "Shop
  hours" was added at the developer's request; the story does not name it. Its body is `<h1>{HEADING}</h1>` followed by
  `<p>{LINE}</p>`.
- `Handler(http.server.BaseHTTPRequestHandler)` handles `do_GET`:
  - For path `/` (any `?query` is dropped first), it answers 200 with
    `Content-Type: text/html; charset=utf-8`, a `Content-Length` header and the page.
  - For any other path, it answers 404 with
    `Content-Type: text/plain; charset=utf-8`, a `Content-Length` header and
    the exact body `No such page`, with no trailing newline. It writes this
    response itself instead of calling `send_error`, which would send an HTML
    error page. Keep the text in a constant: `NOT_FOUND = "No such page"`.
    This body was added at the developer's request; the story asks only for a 404.
- `main()` sets `port = int(os.environ.get("PORT", "8023"))`, creates
  `http.server.HTTPServer(("127.0.0.1", port), Handler)` and calls `serve_forever()`.
- The file ends with `if __name__ == "__main__": main()`.
- The module docstring gives the run command: `PORT=8023 python3 qa/20261223b-s3/serve.py`.

### 2. `tests/test_qa_20261223b_s3_web.py` (new)
The test runs `serve.py` itself, through its own startup path, as the story describes.

- **Module-scoped fixture:**
  - Get a free port: bind a socket to `("127.0.0.1", 0)`, read the port number, then close the socket.
  - Start `serve.py` as a subprocess, with `[sys.executable, <repo>/qa/20261223b-s3/serve.py]`
    and `env={**os.environ, "PORT": str(port)}`.
  - Poll `http://127.0.0.1:<port>/` until it answers, for up to about 10 s.
    If the process exits first, or the time runs out, the fixture fails and
    reports the process's stderr.
  - On teardown, call `terminate()` and then `wait(timeout=5)`. If the wait
    times out, call `kill()`.
- **Tests:**
  - GET `/`: the body contains `<title>Shop hours</title>`,
    `<h1>QA-20261223B-S3 shop hours</h1>` and `Open 9 to 17`.
  - GET `/nope`: `urllib.request.urlopen` raises `urllib.error.HTTPError` with
    code 404. The error's body, read with `err.read().decode()`, equals `No such page`.

This covers the whole chain: `main()` reads `PORT`, binds 127.0.0.1 and serves
the real server. No fake server and no separate `main()` test are needed.

## Decisions
- **The test runs the server as a subprocess, not as `main()` in a thread.**
  `serve_forever()` inside `main()` gives the test no handle to shut the server
  down. A subprocess can be terminated cleanly. It also exercises the script
  exactly as the preview runs it.
- **The free port comes from binding a socket to port 0 and then releasing it.**
  Another process could take the port in the brief gap before the server binds
  it. This is the usual small risk of the technique, and it is acceptable here.
- **What counts as `/`.** The story does not say how a query string is
  treated. The server compares only the path part, because a query string is
  not part of the path. The build log notes this choice. Only the exact path `/`, with or without a query
  string, serves the page. Every other path answers 404 with the plain-text body
  `No such page`.

## Left out
- No change to `.factory/start.sh` or to any other existing file, as the story
  says.
- No README or docs change.

## What this work does not verify: the preview
The story says the project's own Start script already runs this page for the
preview, and gives as one success check that "the page shows the heading and
the line". The Start script lives in the project's Settings, outside the
repository, so this work can neither change it nor verify it.

The repo's `.factory/start.sh` starts only two services: the guestbook on
:5000 and the S1 page on :8000. Nothing in the repository starts
`qa/20261223b-s3/serve.py` on :8023.

So the build verifies the page in two ways only: with pytest, and with a manual
run of the script checked with `curl`. Whether the preview shows the page
depends on the Settings Start script. If the preview doesn't show the page,
look at that script.

How the build reports this check:
- If the build can open the preview, it checks that the page there shows the
  heading and the line, and records the result.
- If it cannot open the preview, its log records the preview check as **not
  done**, with this reason. It must not record that check as passed.

## Verification
- Run the repo's gate from `.factory/testing.md`:
  `pip install -q -e ".[test]" && pytest`. The whole suite should pass,
  including the new file.
- Manual check: run `PORT=18023 python3 qa/20261223b-s3/serve.py &` (not 8023, which the preview may already be using), then:
  - `curl -s localhost:18023/` should show the title, the heading and the line.
  - `curl -s -w ' %{http_code}' localhost:18023/x` should print `No such page 404`.
