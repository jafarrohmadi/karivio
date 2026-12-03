"""
repositories/qa.py
Q&A answer bank and pending recruiter questions (human-in-the-loop).
SQL lives here; handlers and use cases call these methods instead of writing queries.
Every method names the owner (see `require_owner`); there is no "all users" variant.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from infrastructure.repositories import require_owner


class QARepository:
    def __init__(self, db):
        self.db = db

    def get_qa_list(self, category: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if category:
                cur.execute("SELECT * FROM qa_bank WHERE category = %s AND user_id = %s ORDER BY id DESC", (category, user_id))
            else:
                cur.execute("SELECT * FROM qa_bank WHERE user_id = %s ORDER BY id DESC", (user_id,))
            return cur.fetchall()

    def add_qa(self, question: str, answer: str, category: str = "Umum", match_type: str = "contains", user_id: str = "") -> int:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM qa_bank WHERE user_id = %s AND LOWER(TRIM(question)) = LOWER(TRIM(%s)) ORDER BY id DESC LIMIT 1",
                (user_id, question)
            )
            existing = cur.fetchone()
            if existing:
                qa_id = existing["id"]
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s AND user_id = %s",
                    (category, question.strip(), answer.strip(), now, qa_id, user_id)
                )
                return qa_id
            cur.execute("""
                INSERT INTO qa_bank (category, question, answer, match_type, user_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (category, question.strip(), answer.strip(), match_type, user_id, now, now))
            row = cur.fetchone()
            return row["id"]

    def update_qa(self, qa_id: int, question: str, answer: str, category: str = "Umum", user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s AND user_id = %s",
                (category.strip(), question.strip(), answer.strip(), now, qa_id, user_id)
            )
            return cur.rowcount > 0

    def delete_qa(self, qa_id: int, user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM qa_bank WHERE id = %s AND user_id = %s", (qa_id, user_id))
            return cur.rowcount > 0

    def get_pending_questions(self, status: str = "PENDING", user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, platform, job_id, job_title, company, question_text, question_type, options, status, user_answer, created_at, answered_at
                FROM pending_questions
                WHERE status = %s AND user_id = %s
                ORDER BY id DESC
            """, (status, user_id))
            results = []
            for r in cur.fetchall():
                d = dict(r)
                d["question"] = d["question_text"]
                try:
                    d["options"] = json.loads(d.get("options") or "[]")
                except Exception:
                    d["options"] = []
                results.append(d)
            return results

    def answer_question(self, question_id: int, answer: str, user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                UPDATE pending_questions
                SET status = 'ANSWERED', user_answer = %s, answered_at = %s
                WHERE id = %s AND user_id = %s
            """, (answer, now, question_id, user_id))
            return cur.rowcount > 0

    def get_pending_question_text(self, question_id: int, user_id: str) -> Optional[str]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT question_text FROM pending_questions WHERE id = %s AND user_id = %s", (question_id, user_id))
            row = cur.fetchone()
        return row["question_text"] if row else None
