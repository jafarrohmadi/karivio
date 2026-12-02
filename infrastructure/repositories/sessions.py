"""
repositories/sessions.py
Login sessions and password resets.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
from datetime import datetime
from typing import Any, Dict, Optional


class SessionRepository:
    def __init__(self, db):
        self.db = db

    def create_session(self, token: str, user_id: str, expires_at: str):
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO user_sessions (token, user_id, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (token) DO UPDATE SET
                    user_id = EXCLUDED.user_id,
                    expires_at = EXCLUDED.expires_at
            """, (token, user_id, expires_at, now))

    def get_session_user(self, token: str) -> Optional[Dict[str, Any]]:
        if not token:
            return None
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT u.* FROM users u
                JOIN user_sessions s ON u.id = s.user_id
                WHERE s.token = %s AND s.expires_at > %s
            """, (token, now))
            row = cur.fetchone()
            return dict(row) if row else None

    def delete_session(self, token: str):
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE token = %s", (token,))

    def delete_all_user_sessions(self, user_id: str):
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (user_id,))

    def create_password_reset(self, token: str, user_id: str, expires_at: str):
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE password_resets SET used = 1 WHERE user_id = %s AND used = 0", (user_id,))
            cur.execute(
                "INSERT INTO password_resets (token, user_id, expires_at, used, created_at) VALUES (%s, %s, %s, 0, %s)",
                (token, user_id, expires_at, now),
            )

    def consume_password_reset(self, token: str, new_hash: str) -> Optional[str]:
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT user_id FROM password_resets WHERE token = %s AND used = 0 AND expires_at > %s LIMIT 1",
                (token, now),
            )
            row = cur.fetchone()
            if not row:
                return None
            uid = row["user_id"]
            cur.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, uid))
            cur.execute("UPDATE password_resets SET used = 1 WHERE token = %s", (token,))
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (uid,))
            return uid
