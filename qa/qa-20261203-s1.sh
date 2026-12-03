#!/usr/bin/env bash
set -euo pipefail
# PLAY3-19: prints its first argument upper-cased; with no argument prints the usage line and exits 2.
# Usage: qa/qa-20261203-s1.sh <text>   (QA-20261203-S1)
if (($# == 0)); then
	printf '%s\n' 'USAGE: qa-20261203-s1.sh <text>'
	exit 2
fi
printf '%s\n' "$1" | tr '[:lower:]' '[:upper:]'
