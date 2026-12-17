#!/usr/bin/env bash
# Starts the greeting page on port 5173 and waits until it answers.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 page/server.py 5173 &
for _ in $(seq 50); do
  if python3 -c 'import urllib.request as u; u.urlopen("http://127.0.0.1:5173/", timeout=1)' 2>/dev/null; then
    echo "the greeting page answers on 5173"
    exit 0
  fi
  sleep 0.2
done
echo "the greeting page did not answer on http://127.0.0.1:5173/ in 10 s" >&2
exit 1
