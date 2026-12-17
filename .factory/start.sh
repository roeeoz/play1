#!/usr/bin/env bash
# Starts this repository's services for a preview: run by the project's Start
# script (Settings → Environment), after the setup script. Safe to run again.
#   web-hello  Node hello world page   http://localhost:3000/
#   guestbook  Flask JSON API          http://localhost:5000/api/guestbook/entries
set -euo pipefail
cd "$(dirname "$0")/.."

answers() { curl -fs -m 5 -o /dev/null "$1"; }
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

# web-hello: Node built-ins only, nothing to install.
pid=""
if ! answers http://localhost:3000/; then
  echo "== web-hello: npm start on :3000"
  (cd web-hello && PORT=3000 npm start) &
  pid=$!
fi
wait_for web-hello http://localhost:3000/ "$pid"

# guestbook: hot reload only (--reload), never --debug: that would also turn on
# the Werkzeug interactive debugger and its /console on the preview address.
# Its own virtualenv in .venv (git-ignored), reinstalled when
# pyproject.toml changes. The SQLite file goes to instance/ (git-ignored).
if [ ! .venv/.installed -nt pyproject.toml ]; then
  echo "== guestbook: pip install -e . into .venv"
  python3 -m venv .venv
  .venv/bin/pip install -q -e .
  touch .venv/.installed
fi
pid=""
if ! answers http://localhost:5000/api/guestbook/entries; then
  echo "== guestbook: flask run on :5000"
  .venv/bin/flask --app guestbook.app:create_app run --host localhost --port 5000 --reload &
  pid=$!
fi
wait_for guestbook http://localhost:5000/api/guestbook/entries "$pid"
