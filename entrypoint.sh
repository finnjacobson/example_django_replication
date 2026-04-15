#!/usr/bin/env bash
# Entrypoint: wait for RDS MySQL, run migrations, collect static, then exec CMD.
set -euo pipefail

: "${DB_HOST:?DB_HOST is required}"
: "${DB_PORT:=3306}"
: "${DB_USER:?DB_USER is required}"
: "${DB_PASSWORD:?DB_PASSWORD is required}"

echo "[entrypoint] Waiting for MySQL at ${DB_HOST}:${DB_PORT} ..."
for i in $(seq 1 60); do
    if mysqladmin ping \
        -h "${DB_HOST}" \
        -P "${DB_PORT}" \
        -u "${DB_USER}" \
        -p"${DB_PASSWORD}" \
        --silent 2>/dev/null; then
        echo "[entrypoint] MySQL is up."
        break
    fi
    echo "[entrypoint] MySQL not ready yet (attempt ${i}/60), sleeping 2s ..."
    sleep 2
    if [ "${i}" -eq 60 ]; then
        echo "[entrypoint] ERROR: MySQL at ${DB_HOST}:${DB_PORT} did not become reachable in time." >&2
        exit 1
    fi
done

echo "[entrypoint] Running migrations ..."
python manage.py migrate --noinput

echo "[entrypoint] Collecting static files ..."
python manage.py collectstatic --noinput

echo "[entrypoint] Starting app: $*"
exec "$@"
