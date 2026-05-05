set -e

python - <<'PY'
import os
import time

import psycopg2

for _ in range(30):
    try:
        connection = psycopg2.connect(
            dbname=os.environ.get("POSTGRES_DB"),
            user=os.environ.get("POSTGRES_USER"),
            password=os.environ.get("POSTGRES_PASSWORD"),
            host=os.environ.get("POSTGRES_HOST", "db"),
            port=os.environ.get("POSTGRES_PORT", "5432"),
        )
        connection.close()
        break
    except psycopg2.OperationalError:
        time.sleep(1)
else:
    raise SystemExit("PostgreSQL is unavailable")
PY

python manage.py migrate
python manage.py runserver 0.0.0.0:8000
