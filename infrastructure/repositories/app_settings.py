"""
repositories/app_settings.py
Key/value application settings.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
from datetime import datetime


class AppSettingsRepository:
    def __init__(self, db):
        self.db = db

    def get_setting(self, key: str, default: str = "") -> str:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT value FROM app_settings WHERE key = %s", (key,))
            row = cur.fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str):
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO app_settings (key, value, updated_at)
                VALUES (%s, %s, %s)
                ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = EXCLUDED.updated_at
            """, (key, str(value), now))
