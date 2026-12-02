"""
repositories/generated_forms.py
Generated Excel forms and their owners.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional


class GeneratedFormRepository:
    def __init__(self, db):
        self.db = db

    def record_generated_form(self, original_filename: str, output_filename: str, file_path: str, matched_count: int, matched_details: List[str], user_id: str = "usr_demo"):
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
        """Mengembalikan user_id pemilik berkas output (Excel/PDF) untuk validasi Anti-IDOR."""
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT user_id FROM generated_forms WHERE output_filename = %s ORDER BY id DESC LIMIT 1",
                (output_filename,),
            )
            row = cur.fetchone()
            return row["user_id"] if row else None

    def get_generated_forms(self, limit: int = 20, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("""
                    SELECT id, original_filename, output_filename, file_path, matched_count, matched_details_json, created_at
                    FROM generated_forms
                    WHERE user_id = %s
                    ORDER BY id DESC
                    LIMIT %s
                """, (user_id, limit))
            else:
                cur.execute("""
                    SELECT id, original_filename, output_filename, file_path, matched_count, matched_details_json, created_at
                    FROM generated_forms
                    ORDER BY id DESC
                    LIMIT %s
                """, (limit,))
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                try:
                    d["matched_details"] = json.loads(d.get("matched_details_json") or "[]")
                except Exception:
                    d["matched_details"] = []
                rows.append(d)
            return rows
