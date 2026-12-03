"""
repositories/sessions.py
Login sessions and password resets.
SQL lives here; handlers and use cases call these methods instead of writing queries.

Tokens are bearer secrets (a cookie, or an e-mailed link), so only their SHA-256 is stored. The caller keeps
passing and receiving the real token; hashing happens here, on the way in. Reading the table therefore
does not let anyone sign in as somebody else or use a reset link.
"""
import hashlib
from datetime import datetime
from typing import Any, Dict, Optional

from infrastructure.repositories import require_owner


def hash_token(token: str) -> str:
    return hashlib.sha256((token or "").encode("utf-8")).hexdigest()


class SessionRepository:
    def __init__(self, db):
        self.db = db

    def create_session(self, token: str, user_id: str, expires_at: str):
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            # A repeated token only extends its own session; it can never move to another user.
            cur.execute("""
                INSERT INTO user_sessions (token, user_id, expires_at, created_at)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (token) DO UPDATE SET expires_at = EXCLUDED.expires_at
                WHERE user_sessions.user_id = EXCLUDED.user_id
            """, (hash_token(token), user_id, expires_at, now))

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
            """, (hash_token(token), now))
            row = cur.fetchone()
            return dict(row) if row else None

    def delete_session(self, token: str):
        if not token:
            return
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE token = %s", (hash_token(token),))

    def delete_all_user_sessions(self, user_id: str):
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (user_id,))

    def create_password_reset(self, token: str, user_id: str, expires_at: str):
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("UPDATE password_resets SET used = 1 WHERE user_id = %s AND used = 0", (user_id,))
            cur.execute(
                "INSERT INTO password_resets (token, user_id, expires_at, used, created_at) VALUES (%s, %s, %s, 0, %s)",
                (hash_token(token), user_id, expires_at, now),
            )

    def consume_password_reset(self, token: str, new_hash: str) -> Optional[str]:
        now = datetime.now().isoformat()
        digest = hash_token(token)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            # One statement decides who gets the reset, so two requests with the same link cannot both win.
            cur.execute(
                "UPDATE password_resets SET used = 1 WHERE token = %s AND used = 0 AND expires_at > %s RETURNING user_id",
                (digest, now),
            )
            row = cur.fetchone()
            if not row:
                return None
            uid = row["user_id"]
            cur.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, uid))
            cur.execute("DELETE FROM user_sessions WHERE user_id = %s", (uid,))
            return uid
