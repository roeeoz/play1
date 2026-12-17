# df770938 — e2e-preview C: a hello web page and its preview set-up

## Context

The story asks for two things in `roeeoz/play1`:

1. A tiny static page in a new folder `e2e-preview-web/`: an `index.html` whose heading
   is `hello from e2e C`, served by `python3 -m http.server` on port 8123 at localhost.
2. The preview set-up: a `.factory/start.sh` that the project's Start script
   (Settings → Environment) runs to start this page for a story's preview, and proof that
   it works.

"No other change is needed": nothing else in the repository changes.

Checked in the checkout (`halo/feat/df770938-20261217-011834` at `c032df9`, cut from `main`):
- Neither `e2e-preview-web/` nor `.factory/start.sh` exists, on this branch or on any remote
  branch (`git ls-tree -r` on every `origin/*` branch: no `start.sh`, no `e2e-preview*`).
  There is no earlier preview script to reuse.
- `.factory/` holds `testing.md` and `plugins/claims-dev/`, and no `runbook.md`. The
  preview-setup skill says: where a repo has no runbook, add none. So no runbook is added.
- Nothing in the repository uses port 8123 (the guestbook Flask dev server uses 5000), and
  8123 is not 7070 (the platform's port). This workspace has a single checkout, so no
  other repository can hold the port.
- The repo-gate skill (`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`), rule 2:
  a new shell script must be executable and start with a shebang. `hello-world/hello.sh`
  is committed as mode 100755, and `start.sh` does the same.
- The pod has `python3` (3.12, stdlib `http.server`), `curl`, and the Playwright CLI
  (`/usr/local/bin/playwright`, 1.65) for the screenshot.

The script follows the contract in the platform's **preview-setup** skill (dev-toolkit,
`skills/preview-setup/SKILL.md`): it runs from `/workspace` as uid 1000 and finds the
repository from where the script itself lives. It starts the service in the background with
its output left on stdout and stderr, waits until the service answers, and is safe to run
again. The build must invoke that skill (it is matched to `start.sh` / "set up the
preview") and follow its "Prove it" and "Report" sections.

## Changes

### 1. `e2e-preview-web/index.html` (new)

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>hello from e2e C</title>
  <link rel="icon" href="data:,">
</head>
<body>
  <h1>hello from e2e C</h1>
</body>
</html>
```

The heading text is exactly `hello from e2e C`. `<link rel="icon" href="data:,">` stops the
browser from requesting `/favicon.ico`. That request would get a 404 from `http.server`,
which Chromium logs as a console error. The preview-setup skill's proof asks for exactly this
("Open each page with the pod's browser (Playwright) and take a screenshot …: it renders,
with no console error"). The `<title>`, charset and icon lines are the only markup beyond
the heading, and all three are standard boilerplate.

### 2. `.factory/start.sh` (new, mode 100755)

```bash
#!/usr/bin/env bash
# Starts this repository's preview: the static page in e2e-preview-web/, served by
# python3 -m http.server on localhost:8123. Run by the project's Start script
# (Settings → Environment), after the setup script. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."

answers() { curl -fs -m 5 -o /dev/null "$1"; }
is_page() { curl -fs -m 5 "$1" | grep -qF 'hello from e2e C'; }
wait_for() {  # <service> <url> <pid, "" if it already ran>
  local end=$((SECONDS + 90))
  until answers "$2"; do
    if [ -n "${3:-}" ] && ! kill -0 "$3" 2>/dev/null; then
      echo "$1 exited before it answered at $2" >&2
      exit 1
    fi
    if [ "$SECONDS" -ge "$end" ]; then
      echo "$1 did not answer at $2 within 90 s" >&2
      exit 1
    fi
    sleep 1
  done
}

url=http://localhost:8123/
pid=""
if answers "$url"; then
  if ! is_page "$url"; then
    echo "e2e-preview-web: port 8123 is held by another service, not this page" >&2
    exit 1
  fi
else
  echo "== e2e-preview-web: python3 -m http.server on :8123"
  python3 -m http.server 8123 --bind 127.0.0.1 --directory e2e-preview-web &
  pid=$!
fi
wait_for e2e-preview-web "$url" "$pid"
is_page "$url" || { echo "e2e-preview-web: $url answers without the page" >&2; exit 1; }
```

Decisions:
- **Exactly the story's command.** `python3 -m http.server` is stdlib, so the script needs
  no install step, no venv and no environment variables. `python3` comes from `PATH`,
  which is the pod's own Python in a preview.
- **`--bind 127.0.0.1`.** By default `http.server` listens on every interface. The story
  says "at localhost", and the skill asks for localhost only. `--bind localhost` lets
  Python pick IPv4 or IPv6 from the resolver's order, which differs between hosts. The
  IPv4 loopback address is the one that curl and Chromium reach when they dial
  `localhost` (they try `::1` and fall back to `127.0.0.1`), so the bind uses it. The proof
  checks both `http://localhost:8123/` and `http://127.0.0.1:8123/` from the pod. How the
  platform's preview reaches the port is not visible from here. This is an assumption, and the
  report lists it as not proven.
- **`--directory e2e-preview-web`** serves only that folder, not the whole checkout.
- **Background, no redirect.** `&` with nothing else: no `nohup`, no `setsid`, no log file.
  The server's request log is the preview's log. A non-interactive bash does not stop its
  background jobs when it exits, so the server outlives the script on purpose; the run is
  meant to keep serving. The platform stops it when the preview stops, according to the
  preview-setup skill ("every process of the run is stopped with it. One that left the run
  (`setsid`, a daemon mode …) is not"). This build cannot check that, so the report lists it
  as not proven.
- **Idempotent, and only for this page.** If 8123 already serves this page (its body holds
  `hello from e2e C`), the script starts nothing. If something else answers on 8123, it
  fails and names the port, so it never exits 0 while the preview would show another
  service. This matters because the Start script line loops over every checkout, and a
  project may have more than one.
- **`wait_for` with its 90 s limit and "exited before it answered" branch** is kept. It is
  the preview-setup skill's own template, and it turns a server that dies (for example,
  when 8123 is held only on another address) into a clear error rather than a silent exit 0.
- The script does not check any variable, because the page needs none.

### 3. Commit

Make one commit on the work branch with both files. Use `git add --chmod=+x .factory/start.sh`
(or `chmod +x` before `git add`) so the index records mode 100755. Check with
`git ls-files -s .factory/start.sh`. Change no other file: no tests, no README, no CI, no
`pyproject.toml`.

**Departure / assumption:** the story asks for proof that the preview works. The proof is
the runs below, recorded in the build's implementation log. That log is
`stories/df770938/implementation-log.md` in this same `play1` checkout. It is the plan folder,
which the platform keeps for every story, next to `plan.md`. A change only in the plan folder
does not count as a code change, so the MR still changes only the two files above. It is not a
pytest test, because the story says no other change is needed and a test that starts a
server in CI would be a change it did not ask for. The repo's gate (`pytest`) still has to
pass unchanged.

## Verification (the build runs these; results go into the implementation log)

Run them from `/workspace`, as the skill's "Prove it" section says. Run without the turn's
virtualenv, and send output to a log file outside the checkout:

```bash
log=/tmp/df770938-preview/start.log; mkdir -p /tmp/df770938-preview
cd /workspace
env -u VIRTUAL_ENV PATH="${PATH//"${VIRTUAL_ENV:-/none}/bin:"/}" \
  bash -eo pipefail -c 'for s in */.factory/start.sh; do if [ -f "$s" ]; then bash "$s"; fi; done' > "$log" 2>&1
echo "exit $?"
```

1. **From nothing running.** First check that nothing answers on 8123
   (`curl -fs localhost:8123` fails, and `pgrep -af "http.server 8123"` finds nothing). Run
   the line and expect exit 0. Then:
   - `curl -fs http://localhost:8123/ | grep -F '<h1>hello from e2e C</h1>'` and the same
     check against `http://127.0.0.1:8123/` both succeed;
   - Use the pod's browser, which is already installed: the Playwright Node package at
     `/usr/local/lib/node_modules/playwright` (the `/usr/local/bin/playwright` CLI) with
     Chromium under `/ms-playwright`, on Node 22. Run a short script kept in
     `/tmp/df770938-preview/`, with `NODE_PATH=/usr/local/lib/node_modules`. It opens
     `http://localhost:8123/`, collects `console` messages of type `error` and `pageerror`
     events, saves `/tmp/df770938-preview/page.png`, and checks that the `h1` text is
     `hello from e2e C`. Expect no console errors. If the package or browser cannot load,
     do not install anything: report the console check as not proven, and end with
     `environment: <what is missing>`.
2. **Second run.** Run the line again: exit 0 within a few seconds.
   `pgrep -af "http.server 8123"` shows the same single PID as before, and the log
   shows no second `== e2e-preview-web` start line.
3. **After a stop.** Kill that PID, check that 8123 no longer answers, and run the line
   again: exit 0, and the page answers again.
4. **Port held by another service (a failure branch).** Stop the server, start a stand-in
   on 8123 that serves something else (`python3 -m http.server 8123 --bind 127.0.0.1
   --directory /tmp/df770938-preview/other`, with an `index.html` that lacks the heading),
   run the line, and expect a non-zero exit with the "held by another service" message.
   Then kill the stand-in. The `wait_for` timeout and "exited before it answered" branches
   are not exercised, and the log says so.
5. **Clean up.** Kill the server by PID, so the turn leaves nothing running.
6. **Repo gate.** Run `pip install -q -e ".[test]" && pytest` from the repo root
   (`.factory/testing.md`). It passes unchanged, because no Python changed. Check the
   repo-gate rules too: `start.sh` has a shebang and mode 100755, and both files are far
   under 200 KB.

## Report (to end the build's final message, per the skill)

- **Ports:** `e2e-preview-web` in `play1`, port 8123, the only page and the one to open
  first.
- **Start script line** for Settings → Environment:
  `for s in */.factory/start.sh; do if [ -f "$s" ]; then bash "$s"; fi; done`
- **Environment:** none needed.
- **Not started here:** nothing. There are no context repositories and no dependencies.
- **Proven:** runs 1–4 in the build pod, with the screenshot path and the console result.
- **Not proven:** the story's preview itself. The runs copy the Start script line by hand
  in the build pod. The real preview runs only once a person has put that line in the
  project's Settings → Environment and a preview has started. Also not proven: how the
  preview reaches `127.0.0.1:8123`, and that stopping the preview stops the server.

Setting the Start script line in the project's Settings is a person's action in Halo. The
build only reports the line and does not change any setting.
