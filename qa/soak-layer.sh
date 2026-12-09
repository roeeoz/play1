#!/bin/sh
# The soak layer: a long check that keeps a helper process running beside it.
# It needs about fifteen minutes on an idle machine.
( while :; do date -u +%s >> "${TMPDIR:-/tmp}/play1-soak-heartbeat"; sleep 1; done ) &
sleep 900
echo "soak finished"
