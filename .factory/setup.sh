#!/usr/bin/env bash
# .factory/setup.sh — what a factory pod needs before it can build and test
# this repository. It runs each .factory/setup-<what>.sh beside it, in name
# order, passing its arguments on, and stops at the first that fails, with
# that one's exit code. Today that is setup-go.sh alone: the Go toolchain,
# which the agent image does not carry.
#
# A project that works on this repository has its Settings → Environment setup
# script run the setup of every checkout that ships one:
#
#   for setup in */.factory/setup.sh; do if [ -f "$setup" ]; then bash "$setup"; fi; done
#
# The agent runs the project's script at every pod start, as uid 1000, in the
# workspace root, once the checkouts are in place and before the step itself
# (harel-pdlc-infra docs/init-script.md has the contract). So this file runs in
# every pod that has this repository checked out and in no other. Each step
# chooses its source by itself (the internet, or a mirror) and can be told one:
# `--source public|mirror`, or HALO_SETUP_SOURCE (setup-go.sh's header).
#
# Its tests: bash .factory/test-setup.sh
set -euo pipefail

for step in "$(dirname "${BASH_SOURCE[0]}")"/setup-*.sh; do
  [[ -f "$step" ]] || continue
  bash "$step" "$@"
done
