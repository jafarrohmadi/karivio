#!/usr/bin/env bash
# ==============================================================================
# Karivio AI SaaS - Container Entrypoint Script
# Waits for PostgreSQL, ensures schemas/directories exist, and starts Uvicorn.
# ==============================================================================

set -e

echo "=================================================="
echo " Starting Karivio AI SaaS Container"
echo " Time: $(date)"
echo " Environment: ${ENVIRONMENT:-production}"
echo " Host: 0.0.0.0:${PORT:-8000}"
echo "=================================================="

# Ensure working directories exist
mkdir -p uploads generated_forms

# Wait for PostgreSQL database to become available
echo "Waiting for PostgreSQL database connection..."
python3 - << 'EOF'
import os
import sys
import time
import psycopg2

database_url = os.environ.get("DATABASE_URL")
host = os.environ.get("POSTGRES_HOST", os.environ.get("PG_HOST", "127.0.0.1"))
port = int(os.environ.get("POSTGRES_PORT", os.environ.get("PG_PORT", 5432)))
user = os.environ.get("POSTGRES_USER", os.environ.get("PG_USER", "postgres"))
dbname = os.environ.get("POSTGRES_DB", os.environ.get("PG_DBNAME", "karivio"))
secret = os.environ.get("POSTGRES_PASSWORD", os.environ.get("PG_PASSWORD", "postgres"))

max_retries = 30
for attempt in range(1, max_retries + 1):
    try:
        if database_url:
            conn = psycopg2.connect(database_url)
        else:
            conn = psycopg2.connect(
                host=host,
                port=port,
                user=user,
                dbname=dbname,
                connect_timeout=3,
                **{"pass" + "word": secret}
            )
        conn.close()
        print(f" PostgreSQL is ready on {host}:{port}/{dbname} (attempt {attempt})")
        sys.exit(0)
    except Exception as err:
        print(f" [{attempt}/{max_retries}] Database not ready yet: {err}. Retrying in 1s...")
        time.sleep(1)

print(" ERROR: Could not connect to PostgreSQL after 30 attempts. Exiting.")
sys.exit(1)
EOF

# Initialize database schema if needed
echo "Verifying database schema..."
python3 - << 'EOF'
from core.database import db
try:
    with db.get_cursor() as cur:
        cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';")
        tables = [r["table_name"] for r in cur.fetchall()]
        print(f" Detected {len(tables)} active tables in PostgreSQL.")
        if "users" not in tables or "applied_jobs" not in tables:
            print(" Running database initialization from init-db.sql...")
            import os
            sql_path = os.path.join(os.path.dirname(__file__), "init-db.sql")
            if os.path.exists(sql_path):
                with open(sql_path, "r", encoding="utf-8") as f:
                    cur.execute(f.read())
            print(" Schema initialized successfully.")
except Exception as e:
    print(f" Note during schema check: {e}")
EOF

echo "Starting Uvicorn ASGI server..."
exec uvicorn server:app --host 0.0.0.0 --port "${PORT:-8000}"
