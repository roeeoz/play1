#!/usr/bin/env bash
# The greeting contract. Owned by the display team: the signage boards match
# this text exactly, so a change of the greeting is agreed with them first.
set -euo pipefail
want="hello world"
got="$(bash "$(dirname "$0")/../hello-world/hello.sh")"
if [ "$got" != "$want" ]; then
  echo "FAILED greeting contract: hello-world/hello.sh printed \"$got\", the display team's contract is \"$want\""
  exit 1
fi
echo "greeting contract holds: \"$got\""
