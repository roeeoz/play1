#!/usr/bin/env bash
# Writes .data/table.json, the rows the `seeded` Go tests read.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .data
printf '[{"a":2,"b":3,"sum":5},{"a":-1,"b":1,"sum":0}]\n' > .data/table.json
echo "seeded .data/table.json (2 rows)"
