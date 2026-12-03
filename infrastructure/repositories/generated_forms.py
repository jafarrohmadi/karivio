"""
repositories/generated_forms.py
Generated Excel forms and their owners.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from infrastructure.repositories import require_owner


class GeneratedFormRepository:
    def __init__(self, db):
        self.db = db

    def record_generated_form(self, original_filename: str, output_filename: str, file_path: str, matched_count: int, matched_details: List[str], user_id: str = ""):
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO generated_forms (
                    original_filename, output_filename, file_path, matched_count, matched_details_json, user_id, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (original_filename, output_filename, file_path, matched_count, json.dumps(matched_details, ensure_ascii=False), user_id, now))
            row = cur.fetchone()
            return row["id"]

    def get_form_owner(self, output_filename: str) -> Optional[str]:
        """The single user a file belongs to. A name recorded for two different users is ambiguous, and an
        ambiguous file belongs to nobody: the download check then refuses it instead of picking the latest."""
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT user_id FROM generated_forms WHERE output_filename = %s LIMIT 2", (output_filename,))
            owners = [r["user_id"] for r in cur.fetchall()]
            return owners[0] if len(owners) == 1 else None

    def get_generated_forms(self, limit: int = 20, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, original_filename, output_filename, file_path, matched_count, matched_details_json, created_at
                FROM generated_forms
                WHERE user_id = %s
                ORDER BY id DESC
                LIMIT %s
            """, (user_id, limit))
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                try:
                    d["matched_details"] = json.loads(d.get("matched_details_json") or "[]")
                except Exception:
                    d["matched_details"] = []
                rows.append(d)
            return rows

    def file_paths_for_user(self, user_id: str) -> List[str]:
        """Where this user's generated files are on disk (used to erase them with the account)."""
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT file_path FROM generated_forms WHERE user_id = %s AND file_path IS NOT NULL", (user_id,))
            return [r["file_path"] for r in cur.fetchall() if r["file_path"]]
