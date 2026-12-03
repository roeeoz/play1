#!/bin/sh
# PLAY3-24: prints "ZEBRA-CLOCK YYYY-MM-DD TZ" (today's local date in ISO 8601, then the local time zone abbreviation); --help prints one summary line; any other argument is refused on stderr with exit 2.
if [ "$#" -eq 0 ]; then
	now=$(date '+%Y-%m-%d %Z') || exit 1
	printf 'ZEBRA-CLOCK %s\n' "$now"
	exit 0
fi
if [ "$#" -eq 1 ] && [ "$1" = "--help" ]; then
	printf '%s\n' 'Usage: qa/qa-20261203-s2.sh [--help] - prints "ZEBRA-CLOCK " followed by today'\''s local date in ISO 8601 (YYYY-MM-DD) and the local time zone abbreviation.'
	exit 0
fi
if [ "$1" = "--help" ]; then
	bad=$2
else
	bad=$1
fi
printf '%s\n' "qa-20261203-s2.sh: unknown argument: '$bad'" >&2
exit 2
