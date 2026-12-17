#!/usr/bin/env bash
# Starts this repository's preview: the static page in e2e-preview-web/, served by
# python3 -m http.server on localhost:8123. Run by the project's Start script
# (Settings → Environment), after the setup script. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."

answers() { curl -fs -m 5 -o /dev/null "$1"; }
is_page() { curl -fs -m 5 "$1" | grep -F 'hello from e2e C' >/dev/null; }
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
