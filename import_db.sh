#!/usr/bin/env bash
# -----------------------------------------------------------------------------
# One-time MySQL dump import into an AWS RDS MySQL instance.
#
# Prereqs on the machine running this script:
#   - `mysql` CLI installed (apt: default-mysql-client)
#   - `gunzip` available
#   - Network access to the RDS endpoint (EC2 security group must allow it)
#
# Usage:
#   1. Copy .env.example -> .env and fill in real DB_* values
#   2. ./import_db.sh [path/to/dump.sql.gz]
#      (defaults to dbfightfire_2025_12_27_14_08.sql.gz in the current dir)
#
# NOTE: This script loads values from .env so the placeholders below match
#       what Django / docker-compose already use.
# -----------------------------------------------------------------------------
set -euo pipefail

DUMP_FILE="${1:-dbfightfire_2025_12_27_14_08.sql.gz}"

if [ ! -f "${DUMP_FILE}" ]; then
    echo "ERROR: dump file not found: ${DUMP_FILE}" >&2
    echo "Pass the path explicitly: ./import_db.sh path/to/dump.sql.gz" >&2
    exit 1
fi

# Load .env (DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME)
if [ -f ".env" ]; then
    # shellcheck disable=SC2046
    set -a
    . ./.env
    set +a
else
    echo "ERROR: .env not found. Copy .env.example to .env and fill it in." >&2
    exit 1
fi

: "${DB_HOST:?DB_HOST not set in .env}"
: "${DB_PORT:=3306}"
: "${DB_USER:?DB_USER not set in .env}"
: "${DB_PASSWORD:?DB_PASSWORD not set in .env}"
: "${DB_NAME:?DB_NAME not set in .env}"

echo "==> Target: ${DB_USER}@${DB_HOST}:${DB_PORT}/${DB_NAME}"
echo "==> Dump:   ${DUMP_FILE}"

# Sanity-check the connection first
echo "==> Pinging RDS ..."
mysqladmin ping \
    -h "${DB_HOST}" \
    -P "${DB_PORT}" \
    -u "${DB_USER}" \
    -p"${DB_PASSWORD}" \
    --silent

# Ensure the target database exists (CREATE IF NOT EXISTS is idempotent).
# If the dump already contains CREATE DATABASE / USE statements, the import
# will still work; this just guards against empty-target errors.
echo "==> Ensuring database '${DB_NAME}' exists ..."
mysql \
    -h "${DB_HOST}" \
    -P "${DB_PORT}" \
    -u "${DB_USER}" \
    -p"${DB_PASSWORD}" \
    -e "CREATE DATABASE IF NOT EXISTS \`${DB_NAME}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"

# Stream-decompress and pipe into mysql (no temp file needed).
echo "==> Importing dump (this can take a while for a ~200MB gz) ..."
gunzip -c "${DUMP_FILE}" | mysql \
    -h "${DB_HOST}" \
    -P "${DB_PORT}" \
    -u "${DB_USER}" \
    -p"${DB_PASSWORD}" \
    "${DB_NAME}"

echo "==> Import complete."
