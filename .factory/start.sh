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
