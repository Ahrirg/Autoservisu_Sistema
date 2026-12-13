#!/bin/sh
# Container start-up: wait for PostgreSQL, migrate, optionally seed demo data,
# then run the given command (runserver / gunicorn).
#
# `migrate` pirmiausia sukuria domeno lenteles iš DB/script.ddl (jei jų dar nėra,
# žr. apps/main/db_schema.py), o Django migracijos kuria tik techines lenteles.
set -e

if [ -n "$DB_HOST" ]; then
    echo "Laukiama duomenų bazės ${DB_HOST}:${DB_PORT:-5432} ..."
    python - <<'PY'
import os
import sys
import time

import psycopg

params = {
    "host": os.environ["DB_HOST"],
    "port": os.environ.get("DB_PORT", "5432"),
    "dbname": os.environ.get("DB_NAME", "autoservice"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "sslmode": os.environ.get("DB_SSLMODE", "prefer"),
    "connect_timeout": 3,
}
timeout = int(os.environ.get("DB_WAIT_TIMEOUT", "60"))
deadline = time.monotonic() + timeout
while True:
    try:
        psycopg.connect(**params).close()
        print("Duomenų bazė pasiekiama.")
        break
    except psycopg.OperationalError as exc:
        if time.monotonic() > deadline:
            print(f"Nepavyko prisijungti prie DB per {timeout} s: {exc}", file=sys.stderr)
            sys.exit(1)
        time.sleep(1)
PY
fi

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
    python manage.py migrate --noinput
fi

if [ "${SEED_DEMO:-0}" = "1" ]; then
    echo "Pildomi demo duomenys (seed_demo) ..."
    python manage.py seed_demo
fi

exec "$@"
