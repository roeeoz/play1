# df770938 — implementation log

## What changed

One commit on `halo/feat/df770938-20261217-011834`, with two new files and nothing else:

- `e2e-preview-web/index.html`: a static page whose `<h1>` is `hello from e2e C`. Beyond the
  heading it has a `<title>`, a charset line and `<link rel="icon" href="data:,">`. The icon
  line stops the browser asking for `/favicon.ico`, which would get a 404 and log a console
  error.
- `.factory/start.sh` (mode 100755, shebang `#!/usr/bin/env bash`): starts
  `python3 -m http.server 8123 --bind 127.0.0.1 --directory e2e-preview-web` in the
  background. It waits until the page answers on `http://localhost:8123/` (90 s limit, and it
  fails if the server exits first). If 8123 already serves this page, it starts nothing. If
  8123 answers with anything else, it fails with "port 8123 is held by another service". It
  needs no variables and installs nothing.

No runbook was added: the repository has no `.factory/runbook.md`.

## Departure from the plan

- In `is_page`, the plan had `curl … | grep -qF 'hello from e2e C'`. The script runs under
  `set -o pipefail`, and `grep -q` can exit as soon as it finds a match. If curl is still
  writing at that point, it gets SIGPIPE and the pipe fails, even though the page is right.
  The script now uses `grep -F 'hello from e2e C' >/dev/null`, which reads all of its input.
  The behaviour is otherwise the same.

## Proof (run in the build pod)

Each run used the Start script line, from `/workspace`, without the turn's virtualenv, with
its output in `/tmp/df770938-preview/start*.log` (outside the checkout):
`for s in */.factory/start.sh; do if [ -f "$s" ]; then bash "$s"; fi; done`

1. **From nothing running.** Before the run nothing answered on 8123. The run exited 0 in
   about 1.3 s. `curl` against both `http://localhost:8123/` and `http://127.0.0.1:8123/`
   returned `<h1>hello from e2e C</h1>`. A Playwright Chromium script
   (`NODE_PATH=/usr/local/lib/node_modules`) opened `http://localhost:8123/` and got HTTP 200,
   `h1` = `hello from e2e C` and no console errors or page errors. The screenshot is at
   `/tmp/df770938-preview/page.png` in the pod (not committed) and shows the heading.
2. **Second run.** Exited 0 in 0.08 s with nothing started. The same single server process
   was still running, and there was no second `== e2e-preview-web` line.
3. **After a stop.** I killed the server and checked that 8123 no longer answered. The run
   exited 0, a new server started, and the page answered again.
4. **Port held by another service.** I started a stand-in `http.server` on 127.0.0.1:8123
   serving a page without the heading. The run exited 1 with
   `e2e-preview-web: port 8123 is held by another service, not this page`.
5. **Clean up.** I stopped all servers by PID, and nothing is left on 8123.

Repo gate: `pip install -e ".[test]" && pytest` in the turn's virtualenv gave 174 passed. The
repo-gate layout rules hold: the new shell script has a shebang and is recorded as 100755, no
Python changed, and both files are under 1 KB. There is no shellcheck in the pod; `bash -n`
passes.

## Not verified

- The `wait_for` timeout branch and the "exited before it answered" branch were not run.
- The real story preview has not run. The Start script line above has to be set by a person
  in the project's Settings → Environment. Once a preview has run, still to confirm: that it
  reaches the server bound on `127.0.0.1:8123`, and that stopping the preview stops the
  server.
