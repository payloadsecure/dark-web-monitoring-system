#!/usr/bin/env bash
# rotate-tor.sh - request NEWNYM via Tor control port.
# Usage: ./rotate-tor.sh [TOR_HOST] [TOR_CONTROL_PORT] [TOR_CONTROL_PASS]
TOR_HOST=${1:-torproxy}
TOR_CONTROL_PORT=${2:-9051}
TOR_CONTROL_PASS=${3:-""}

if [[ -n "$TOR_CONTROL_PASS" ]]; then
  echo -e "AUTHENTICATE \"$TOR_CONTROL_PASS\"\r\nsignal NEWNYM\r\nQUIT" | nc ${TOR_HOST} ${TOR_CONTROL_PORT}
else
  echo -e "signal NEWNYM\r\nquit" | nc ${TOR_HOST} ${TOR_CONTROL_PORT}
fi

echo "Requested NEWNYM from ${TOR_HOST}:${TOR_CONTROL_PORT}"
