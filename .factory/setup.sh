#!/usr/bin/env bash
# The tool the greeting page needs, installed once under HOME.
set -euo pipefail
tool="$HOME/.local/bin/greeting-tool"
if [ -x "$tool" ]; then
  echo "greeting-tool: already installed"
else
  echo "greeting-tool: installing"
  sleep 20
  mkdir -p "${tool%/*}"
  printf '#!/bin/sh\necho greeting-tool 1\n' > "$tool"
  chmod +x "$tool"
fi
echo "greeting setup version 2"
