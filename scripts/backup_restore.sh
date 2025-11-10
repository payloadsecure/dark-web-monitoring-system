#!/usr/bin/env bash
set -euo pipefail

ACTION=$1
OUTDIR=${2:-/tmp/dwms_backups}
mkdir -p "${OUTDIR}"

PG_USER=${PG_USER:-payload}
PG_DB=${PG_DB:-payloaddb}
PG_HOST=${PG_HOST:-localhost}
PG_PORT=${PG_PORT:-5432}
GPG_RECIPIENT=${GPG_RECIPIENT:-you@example.com}

timestamp() { date -u +"%Y%m%dT%H%M%SZ"; }

if [[ "$ACTION" == "backup" ]]; then
  F="${OUTDIR}/dwms_${timestamp()}.sql"
  echo "Dumping DB to ${F} ..."
  pg_dump -h ${PG_HOST} -p ${PG_PORT} -U ${PG_USER} -F c -b -v -f "${F}" ${PG_DB}
  echo "Encrypting with gpg to ${F}.gpg ..."
  gpg --encrypt --recipient "${GPG_RECIPIENT}" --output "${F}.gpg" "${F}"
  gzip -9 "${F}" || true
  echo "Done. Encrypted backup: ${F}.gpg"
elif [[ "$ACTION" == "restore" ]]; then
  FILE="$3"
  if [[ -z "$FILE" ]]; then
    echo "Usage: $0 restore /path/to/file.gpg"
    exit 2
  fi
  TMPF=$(mktemp)
  echo "Decrypting..."
  gpg --output "${TMPF}" --decrypt "${FILE}"
  echo "Restoring..."
  pg_restore -h ${PG_HOST} -p ${PG_PORT} -U ${PG_USER} -d ${PG_DB} -v "${TMPF}"
  rm -f "${TMPF}"
  echo "Restore complete."
else
  echo "Usage: $0 backup|restore [outdir]|restore file"
  exit 2
fi
