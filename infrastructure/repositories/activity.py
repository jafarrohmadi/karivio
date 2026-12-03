"""
repositories/activity.py
Activity logs.
SQL lives here; handlers and use cases call these methods instead of writing queries.

An event that belongs to nobody in particular (an admin confirming an invoice, "account deleted") is stored with
user_id NULL. It used to fall back to the demo account, which attached it to a user that does not exist in production.
Reading logs always names the owner.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from infrastructure.repositories import require_owner


class ActivityRepository:
    def __init__(self, db):
        self.db = db

    def log_activity(self, source: str, event_type: str, message: str, metadata: Optional[Dict] = None, user_id: Optional[str] = None):
        now = datetime.now().isoformat()
        meta_str = json.dumps(metadata or {}, ensure_ascii=False)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO activity_logs (source, event_type, message, metadata_json, user_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (source, event_type, message, meta_str, user_id or None, now))

    def get_recent_logs(self, limit: int = 50, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, source, event_type, message, metadata_json, created_at
                FROM activity_logs
                WHERE user_id = %s
                ORDER BY id DESC
                LIMIT %s
            """, (user_id, limit))
            return cur.fetchall()

    def clear_bot_logs(self, user_id: str) -> None:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            conn.execute("DELETE FROM activity_logs WHERE user_id = %s AND source = 'bot'", (user_id,))
