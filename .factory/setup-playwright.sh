#!/usr/bin/env bash
# .factory/setup-playwright.sh — the Chromium of the Playwright this
# repository's package-lock.json pins, which `npm test` launches. The agent
# image carries a Playwright of its own with its Chromium in
# PLAYWRIGHT_BROWSERS_PATH, and the revision this repository's Playwright needs
# is not there unless the two versions agree. .factory/setup.sh runs this file.
#
# 1. The pinned Playwright's dry run names where its browsers go (Chromium,
#    its headless shell, FFmpeg). Each one complete there: nothing to do.
# 2. Otherwise the download host gets a 10 s connect probe, then
#    `playwright install chromium` gets 300 s.
#
# The host is the source's:
#   public  https://cdn.playwright.dev, Playwright's CDN;
#   mirror  PLAYWRIGHT_DOWNLOAD_HOST, a proxy of that CDN (a raw proxy repository,
#           harel-pdlc-infra docs/package-registries.md).
# The source is `mirror` when PLAYWRIGHT_DOWNLOAD_HOST is set, else `public`;
# `--source public|mirror` or HALO_SETUP_SOURCE names it instead (the flag
# wins). `mirror` with no PLAYWRIGHT_DOWNLOAD_HOST fails at once.
#
# A failure is one line on stderr, naming the source and what chose it, and
# the cause npx or Playwright gave. A mirror's URL may carry a credential: what
# this prints has it masked.
#
# Its tests: bash .factory/test-setup.sh
set -euo pipefail

PUBLIC_HOST="https://cdn.playwright.dev"
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

ctx="playwright setup"
say() { echo "$ctx: $*"; }
die() { echo "$ctx: $*" >&2; exit 1; }
mask() { sed -E 's#://[^/@[:space:]]*@#://***@#g'; }

flag=""
while [ $# -gt 0 ]; do
  case "$1" in
    --source)
      [ $# -ge 2 ] || die "--source needs a value: public or mirror"
      flag="$2"
      shift 2
      ;;
    *) die "unknown argument $1 (usage: setup-playwright.sh [--source public|mirror])" ;;
  esac
done

if [ -n "$flag" ]; then
  source="$flag" why="--source"
elif [ -n "${HALO_SETUP_SOURCE:-}" ]; then
  source="$HALO_SETUP_SOURCE" why="HALO_SETUP_SOURCE"
elif [ -n "${PLAYWRIGHT_DOWNLOAD_HOST:-}" ]; then
  source=mirror why="PLAYWRIGHT_DOWNLOAD_HOST is set"
else
  source=public why="no PLAYWRIGHT_DOWNLOAD_HOST"
fi
case "$source" in
  public | mirror) ;;
  *) die "source '$source' (from $why) is neither public nor mirror" ;;
esac
ctx="playwright setup ($source, $why)"

if [ "$source" = mirror ]; then
  [ -n "${PLAYWRIGHT_DOWNLOAD_HOST:-}" ] \
    || die "no PLAYWRIGHT_DOWNLOAD_HOST is set: the mirror source is a proxy of $PUBLIC_HOST that it names"
  host="$PLAYWRIGHT_DOWNLOAD_HOST"
else
  unset PLAYWRIGHT_DOWNLOAD_HOST
  host="$PUBLIC_HOST"
fi

version="$(node -e '
  const lock = require(process.argv[1]);
  const pinned = (lock.packages || {})["node_modules/playwright"];
  if (!pinned) process.exit(1);
  console.log(pinned.version);
' "$repo/package-lock.json")" || die "package-lock.json pins no playwright"

log="$(mktemp "${TMPDIR:-/tmp}/setup-playwright.XXXXXX")"
trap 'rm -f "$log"' EXIT
# reason: the log's first line that names an error, else its last line. npm
# and Playwright print the cause first, then a summary and a stack trace.
reason() { { grep -i -m 1 'error' "$log" || grep -v '^[[:space:]]*$' "$log" | tail -n 1; } | mask | cut -c 1-300; }

cd "$repo"
code=0
timeout 120 npx -y "playwright@$version" install --dry-run chromium >"$log" 2>&1 || code=$?
[ "$code" -ne 124 ] \
  || die "Playwright $version's dry run did not finish within 120 s (npx first fetches playwright@$version from the npm registry)"
[ "$code" -eq 0 ] || die "Playwright $version's dry run failed (exit $code): $(reason)"

missing=0 places=0
while IFS= read -r place; do
  places=$((places + 1))
  [ -f "$place/INSTALLATION_COMPLETE" ] || missing=$((missing + 1))
done < <(sed -n 's/^[[:space:]]*Install location:[[:space:]]*//p' "$log")
[ "$places" -gt 0 ] || die "Playwright $version's dry run names no install location: $(reason)"
if [ "$missing" -eq 0 ]; then
  say "Chromium for Playwright $version is already installed"
  exit 0
fi

code=0
curl -sS -o /dev/null --connect-timeout 10 --max-time 30 "$host" 2>/dev/null || code=$?
[ "$code" -eq 0 ] \
  || die "$(printf '%s' "$host" | mask) cannot be reached (curl exit $code), so Chromium for Playwright $version was not installed"

code=0
timeout 300 npx -y "playwright@$version" install chromium >"$log" 2>&1 || code=$?
[ "$code" -ne 124 ] || die "installing Chromium for Playwright $version stopped at 300 s: $(reason)"
[ "$code" -eq 0 ] || die "installing Chromium for Playwright $version failed (exit $code): $(reason)"
say "installed Chromium for Playwright $version in ${SECONDS}s"
