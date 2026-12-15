#!/usr/bin/env bash
# .factory/setup-go.sh — the Go this repository builds with, for a factory pod
# or a developer machine, from the one source its network has.
#
#   bash .factory/setup-go.sh [--source public|mirror]
#
# .factory/setup.sh runs it in a factory pod (its header has the project's
# setup line). In order, it:
#
#  1. keeps a Go that is already there: the pinned Go linked in
#     $HOME/.local/bin, a Go on PATH that is not that link (the image's, or the
#     developer machine's), or the pinned Go another role of this workspace
#     installed, linked from $HALO_AGENT_ROLE_HOMES;
#  2. otherwise downloads the pinned Go from the source into
#     $HOME/.local/go-sdk and links go and gofmt into $HOME/.local/bin, which
#     the agent puts on the PATH of everything it starts;
#  3. probes the modules: `go mod download` in this checkout, which also fills
#     the module cache in HOME for the build and the tests that follow.
#
# The sources:
#  public  the release archive from https://go.dev/dl, or from GO_DL_BASE, a
#          mirror of it.
#  mirror  the Go module proxy: Go publishes each release as the module
#          golang.org/toolchain (version v0.0.1-go<version>.linux-<arch>), so a
#          mirror of the module proxy serves Go itself. The proxy is the first
#          entry of GOPROXY, as `go` reads it: the environment's when set, else
#          the GOENV file's (the file the platform mounts: harel-pdlc-infra
#          docs/package-registries.md). `go` would refuse this module without
#          the public checksum database, so curl fetches the zip and the script
#          checks it against the sha256 pinned below.
# --source wins, then HALO_SETUP_SOURCE; else mirror where GOPROXY names a
# module proxy (not direct or off), public where it names none.
#
# It fails fast: every download gives up after 10 s without a connection or
# 300 s in all, the module probe after 300 s. A failure is one line on stderr
# that names the source and what it was chosen by, e.g.
# `go setup (mirror, from GOENV): ...`. No URL of a source is printed, nor the
# proxy's host: a URL may carry a credential, and the pod log is read by many.
#
# HOME is, on a story's or an epic's workspace, that workspace's own folder
# for the step's role on the workspace volume, so the workspace's first pod
# pays for the download (9 to 30 s), and the first pod of another role links to
# that Go where it sees the other roles' HOMEs, read-only, under
# $HALO_AGENT_ROLE_HOMES. What a project's setup script runs as: harel-pdlc-infra
# docs/init-script.md.
#
# GO_VERSION is go.mod's `go` line (internal/repoguard holds the two together).
# The checksums are that release's: the archives' from
# https://go.dev/dl/?mode=json&include=all, the toolchain module zips' from
# https://proxy.golang.org. A version bump replaces all five.
#
# Its tests: bash .factory/test-setup.sh
set -euo pipefail

GO_VERSION="${GO_VERSION:-1.24.2}"
GO_SHA256_AMD64="${GO_SHA256_AMD64:-68097bd680839cbc9d464a0edce4f7c333975e27a90246890e9f1078c7e702ad}"
GO_SHA256_ARM64="${GO_SHA256_ARM64:-756274ea4b68fa5535eb9fe2559889287d725a8da63c6aae4d5f23778c229f4b}"
GO_ZIP_SHA256_AMD64="${GO_ZIP_SHA256_AMD64:-e02960c4d165acfa85817fbdd4eccee35cdd28f6bda666c7f8e495fb9549944f}"
GO_ZIP_SHA256_ARM64="${GO_ZIP_SHA256_ARM64:-1b55a9284d37490c0effe3b9b092797fe81fc60551478d4271c33ed3e4c0d5bb}"
GO_DL_BASE="${GO_DL_BASE:-https://go.dev/dl}"

CHECKOUT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PREFIX="go setup"
say() { echo "$PREFIX: $*"; }
die() { echo "$PREFIX: $*" >&2; exit 1; }

# The unpacked Go of an install that has not been linked: removed on any exit.
DIR=""
trap '[[ -z "$DIR" ]] || rm -rf "$DIR"' EXIT

# module_proxy: sets PROXY to the first entry of the GOPROXY `go` would read,
# PROXY_FROM to where it was read, and, where it names no module proxy, NO_PROXY
# to why. PROXY is never printed: it carries the mirror's credential.
PROXY="" PROXY_FROM="" NO_PROXY=""
module_proxy() {
  local proxy="${GOPROXY:-}" line
  if [[ -n "$proxy" ]]; then
    PROXY_FROM=GOPROXY
  elif [[ -z "${GOENV:-}" ]]; then
    NO_PROXY="no GOPROXY and no GOENV file"
    return 0
  elif [[ ! -f "$GOENV" ]]; then
    NO_PROXY="no GOPROXY, and no GOENV file at '$GOENV'"
    return 0
  else
    PROXY_FROM=GOENV
    while IFS= read -r line || [[ -n "$line" ]]; do
      if [[ "$line" == GOPROXY=* ]]; then proxy="${line#GOPROXY=}"; fi
    done <"$GOENV"
  fi
  proxy="${proxy%%[,|]*}"
  proxy="${proxy%$'\r'}"
  case "$proxy" in
    "" | direct | off) NO_PROXY="$PROXY_FROM names no module proxy (its first entry is '${proxy:-empty}')" ;;
    *) PROXY="${proxy%/}" ;;
  esac
}

# choose_source <--source value or empty>: sets SOURCE, and PREFIX to name it
# and what it was chosen by.
SOURCE=""
choose_source() {
  local why
  if [[ -n "$1" ]]; then
    SOURCE="$1" why="from --source"
  elif [[ -n "${HALO_SETUP_SOURCE:-}" ]]; then
    SOURCE="$HALO_SETUP_SOURCE" why="from HALO_SETUP_SOURCE"
  elif [[ -n "$PROXY" ]]; then
    SOURCE=mirror why="from $PROXY_FROM"
  else
    SOURCE=public why="$NO_PROXY"
  fi
  case "$SOURCE" in
    public | mirror) ;;
    *) die "the source is public or mirror, not '$SOURCE' ($why)" ;;
  esac
  PREFIX="go setup ($SOURCE, $why)"
}

# go_linked: $HOME/.local/bin/go is the pinned Go. GOTOOLCHAIN=local asks for
# the version of the Go that is linked, not of one a go.mod or the environment
# would have it switch to.
go_linked() {
  [[ -x "$HOME/.local/bin/go" ]] \
    && [[ "$(GOTOOLCHAIN=local "$HOME/.local/bin/go" env GOVERSION)" == "go$GO_VERSION" ]]
}

# sibling_go: the root of the pinned Go another role of this workspace
# installed, as this pod sees it. Every role's HOME is /tmp in its own pod, so
# the link a role left names its Go under $HOME, and that path is read under
# the role's folder of $HALO_AGENT_ROLE_HOMES instead.
sibling_go() {
  local roles="${HALO_AGENT_ROLE_HOMES:-}" home target go
  [[ -n "$roles" && -d "$roles" ]] || return 1
  for home in "$roles"/*; do
    target="$(readlink "$home/.local/bin/go")" || continue
    [[ "$target" == "$HOME"/*/bin/go ]] || continue
    go="$home${target#"$HOME"}"
    if [[ -x "$go" && -x "${go%/go}/gofmt" ]] \
      && [[ "$(GOTOOLCHAIN=local "$go" env GOVERSION)" == "go$GO_VERSION" ]]; then
      echo "${go%/bin/go}"
      return 0
    fi
  done
  return 1
}

# link_go <goroot>: go and gofmt of <goroot> linked into $HOME/.local/bin. Each
# link is put in place by a rename, so a pod starting meanwhile finds the old
# link or the new one; go last, since go_linked reads go alone.
link_go() {
  local bin="$HOME/.local/bin" tool next
  mkdir -p "$bin"
  for tool in gofmt go; do
    next="$(mktemp -u "$bin/.$tool.XXXXXX")"
    ln -s "$1/bin/$tool" "$next"
    mv -f "$next" "$bin/$tool"
  done
}

# download <url> <file> <what>: <url> to <file>, within the time limits. A
# failure is said by curl's exit code and the HTTP status, never by curl's own
# message, which names the host. Connection refused is not retried; a timeout
# or a 5xx is, once, when it comes within 30 s.
download() {
  local code="" rc=0 why
  code="$(curl -fsL --connect-timeout 10 --max-time 300 --retry 1 --retry-max-time 30 \
    -w '%{http_code}' -o "$2" "$1")" || rc=$?
  ((rc != 0)) || return 0
  case "$rc:$code" in
    *:[45]??) why="it answered HTTP $code" ;;
    6:*) why="its host name does not resolve" ;;
    7:*) why="no connection to it (refused or unreachable)" ;;
    28:*) why="it did not answer within the time limit (10 s to connect, 300 s in all)" ;;
    *) why="curl exit $rc" ;;
  esac
  die "$3 could not be downloaded: $why"
}

# check_sum <file> <sha256> <what>
check_sum() {
  echo "$2  $1" | sha256sum -c - >/dev/null 2>&1 \
    || die "$3 does not match its pinned sha256 ($2)"
}

# fetch_public <arch> <sha256>: the release archive, unpacked as $DIR/go.
fetch_public() {
  local archive="go$GO_VERSION.linux-$1.tar.gz"
  download "$GO_DL_BASE/$archive" "$DIR/$archive" "$archive"
  check_sum "$DIR/$archive" "$2" "$archive"
  tar -C "$DIR" -xzf "$DIR/$archive" 2>/dev/null || die "$archive could not be unpacked"
  rm "$DIR/$archive"
}

# fetch_mirror <arch> <sha256>: golang.org/toolchain from the module proxy,
# unpacked as $DIR/go. The agent image has python3 and no unzip. A module zip
# keeps no file modes, so the commands are made executable, as `go` does with
# a toolchain it downloads itself.
fetch_mirror() {
  local version="v0.0.1-go$GO_VERSION.linux-$1"
  local what="golang.org/toolchain@$version" zip="$DIR/$version.zip"
  [[ -n "$PROXY" ]] || die "no module proxy to take Go from: $NO_PROXY"
  download "$PROXY/golang.org/toolchain/@v/$version.zip" "$zip" "$what"
  check_sum "$zip" "$2" "$what"
  if ! { python3 -m zipfile -e "$zip" "$DIR" \
    && mv "$DIR/golang.org/toolchain@$version" "$DIR/go" \
    && rm -rf "$zip" "$DIR/golang.org" \
    && chmod +x "$DIR"/go/bin/* "$DIR"/go/pkg/tool/*/*; } >/dev/null 2>&1; then
    die "$what could not be unpacked"
  fi
}

# install_go: sets GO to the go the module probe runs.
GO=""
install_go() {
  local bin="$HOME/.local/bin" found arch tar_sum zip_sum sdk

  if go_linked; then
    GO="$bin/go"
    say "Go $GO_VERSION is already installed ($(readlink "$bin/go"))"
    return 0
  fi
  # A go that is not this script's link belongs to the image or to the
  # developer machine the script runs on: that Go stays in charge.
  if found="$(command -v go)" && [[ "$found" != "$bin/go" ]]; then
    GO="$found"
    say "leaving the Go already on PATH ($found)"
    return 0
  fi
  if sdk="$(sibling_go)"; then
    link_go "$sdk"
    GO="$bin/go"
    say "linked the Go $GO_VERSION another role of this workspace installed ($sdk)"
    return 0
  fi

  [[ "$(uname -s)" == "Linux" ]] \
    || die "no Go on PATH, and this script installs Go on Linux only (this is $(uname -s)): install Go $GO_VERSION here"
  case "$(uname -m)" in
    x86_64) arch=amd64 tar_sum="$GO_SHA256_AMD64" zip_sum="$GO_ZIP_SHA256_AMD64" ;;
    aarch64 | arm64) arch=arm64 tar_sum="$GO_SHA256_ARM64" zip_sum="$GO_ZIP_SHA256_ARM64" ;;
    *) die "no Go $GO_VERSION archive is pinned for $(uname -m)" ;;
  esac

  # Each install unpacks into a directory of its own and the links move to it
  # last: the project's script runs before the story's turn lock, so two pods
  # of one role may start on the same cold HOME at once. What a pod killed half
  # way, or an earlier GO_VERSION, left in go-sdk stays until the workspace is
  # reclaimed.
  mkdir -p "$bin" "$HOME/.local/go-sdk"
  DIR="$(mktemp -d "$HOME/.local/go-sdk/go$GO_VERSION.XXXXXX")"
  say "installing Go $GO_VERSION ($arch) into $DIR"
  if [[ "$SOURCE" == public ]]; then
    fetch_public "$arch" "$tar_sum"
  else
    fetch_mirror "$arch" "$zip_sum"
  fi
  GO="$bin/go"
  if go_linked; then
    say "another pod installed Go $GO_VERSION meanwhile ($(readlink "$bin/go"))"
    return 0
  fi
  link_go "$DIR/go"
  DIR=""
  say "installed in ${SECONDS}s: $("$bin/go" version)"
}

# redact: stdin with every URL, and the module proxy's host, left out.
redact() {
  local host="${PROXY#*://}"
  host="${host#*@}"
  host="${host%%[/:]*}"
  sed -E -e 's#[[:alpha:]][[:alnum:]+.-]*://[^[:space:]"]*#<url>#g' \
    ${host:+-e "s#${host//./\\.}#<proxy>#g"}
}

# probe_modules: go.mod's modules, fetched by the Go that is set up.
probe_modules() {
  local out rc=0 last start=$SECONDS
  out="$(cd "$CHECKOUT" && timeout 300 "$GO" mod download 2>&1)" || rc=$?
  if ((rc == 124)); then
    die "the module probe (go mod download) did not finish within 300 s"
  elif ((rc != 0)); then
    last="$(printf '%s\n' "$out" | sed '/^[[:space:]]*$/d' | tail -n 1 | redact)"
    die "the module probe (go mod download) failed: ${last:-exit $rc}"
  fi
  say "the modules of go.mod can be fetched ($((SECONDS - start))s)"
}

source_flag="" flag_given=""
while (($# > 0)); do
  case "$1" in
    --source)
      [[ $# -ge 2 ]] || die "--source takes public or mirror"
      source_flag="$2" flag_given=1
      shift 2
      ;;
    --source=*)
      source_flag="${1#--source=}" flag_given=1
      shift
      ;;
    *) die "unknown argument '$1' (usage: setup-go.sh [--source public|mirror])" ;;
  esac
done
[[ -z "$flag_given" || -n "$source_flag" ]] || die "--source takes public or mirror"

module_proxy
choose_source "$source_flag"
install_go
probe_modules
