"""
repositories/activity.py
Activity logs.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional


class ActivityRepository:
    def __init__(self, db):
        self.db = db

    def log_activity(self, source: str, event_type: str, message: str, metadata: Optional[Dict] = None, user_id: str = "usr_demo"):
        now = datetime.now().isoformat()
        meta_str = json.dumps(metadata or {}, ensure_ascii=False)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO activity_logs (source, event_type, message, metadata_json, user_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (source, event_type, message, meta_str, user_id, now))

    def get_recent_logs(self, limit: int = 50, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("""
                    SELECT id, source, event_type, message, metadata_json, created_at
                    FROM activity_logs
                    WHERE user_id = %s
                    ORDER BY id DESC
                    LIMIT %s
                """, (user_id, limit))
            else:
                cur.execute("""
                    SELECT id, source, event_type, message, metadata_json, created_at
                    FROM activity_logs
                    ORDER BY id DESC
                    LIMIT %s
                """, (limit,))
            return cur.fetchall()

    def clear_bot_logs(self, user_id: str) -> None:
        with self.db.get_conn() as conn:
            conn.execute("DELETE FROM activity_logs WHERE user_id = %s AND source = 'bot'", (user_id,))
