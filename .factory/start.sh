#!/usr/bin/env bash
# Starts this repository's services for a preview: run by the project's Start
# script (Settings -> Environment), after the setup script. Safe to run again.
#   - guestbook API          http://localhost:5000/api/guestbook/entries
#   - QA-20261218-S1 page    http://localhost:8000/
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

# The repo's own packages, in a git-ignored .venv inside the checkout;
# reinstalled only when pyproject.toml changed since the last install.
if [ ! .venv/.installed -nt pyproject.toml ]; then
  echo "== play1: install into .venv (pip install -e .)"
  [ -x .venv/bin/python ] || python3 -m venv .venv
  .venv/bin/python -m pip install -q -e .
  touch .venv/.installed
fi

pid=""
if ! answers http://localhost:5000/api/guestbook/entries; then
  echo "== guestbook: flask run on :5000"
  .venv/bin/python -m flask --app 'guestbook.app:create_app()' run --host 127.0.0.1 --port 5000 &
  pid=$!
fi
wait_for guestbook http://localhost:5000/api/guestbook/entries "$pid"

pid=""
if ! answers http://localhost:8000/; then
  echo "== qa-20261218-s1: greeting page on :8000"
  PORT=8000 .venv/bin/python qa/qa_20261218_s1_web.py &
  pid=$!
fi
wait_for qa-20261218-s1 http://localhost:8000/ "$pid"
