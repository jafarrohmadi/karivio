"""
repositories/qa.py
Q&A answer bank and pending recruiter questions (human-in-the-loop).
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import json
from datetime import datetime
from typing import Any, Dict, List, Optional


class QARepository:
    def __init__(self, db):
        self.db = db

    def get_qa_list(self, category: Optional[str] = None, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if category and user_id:
                cur.execute("SELECT * FROM qa_bank WHERE category = %s AND user_id = %s ORDER BY id DESC", (category, user_id))
            elif category:
                cur.execute("SELECT * FROM qa_bank WHERE category = %s ORDER BY id DESC", (category,))
            elif user_id:
                cur.execute("SELECT * FROM qa_bank WHERE user_id = %s ORDER BY id DESC", (user_id,))
            else:
                cur.execute("SELECT * FROM qa_bank ORDER BY id DESC")
            return cur.fetchall()

    def add_qa(self, question: str, answer: str, category: str = "Umum", match_type: str = "contains", user_id: str = "usr_demo") -> int:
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
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s",
                    (category, question.strip(), answer.strip(), now, qa_id)
                )
                return qa_id
            cur.execute("""
                INSERT INTO qa_bank (category, question, answer, match_type, user_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
            """, (category, question.strip(), answer.strip(), match_type, user_id, now, now))
            row = cur.fetchone()
            return row["id"]

    def update_qa(self, qa_id: int, question: str, answer: str, category: str = "Umum", user_id: Optional[str] = None) -> bool:
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s AND user_id = %s",
                    (category.strip(), question.strip(), answer.strip(), now, qa_id, user_id)
                )
            else:
                cur.execute(
                    "UPDATE qa_bank SET category = %s, question = %s, answer = %s, updated_at = %s WHERE id = %s",
                    (category.strip(), question.strip(), answer.strip(), now, qa_id)
                )
            return cur.rowcount > 0

    def delete_qa(self, qa_id: int, user_id: Optional[str] = None) -> bool:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if user_id:
                cur.execute("DELETE FROM qa_bank WHERE id = %s AND user_id = %s", (qa_id, user_id))
            else:
                cur.execute("DELETE FROM qa_bank WHERE id = %s", (qa_id,))
            return cur.rowcount > 0

    def get_pending_questions(self, status: str = "PENDING", user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            sql = """
                SELECT id, platform, job_id, job_title, company, question_text, question_type, options, status, user_answer, created_at, answered_at
                FROM pending_questions
                WHERE status = %s
            """
            params: list = [status]
            if user_id:
                sql += " AND user_id = %s"
                params.append(user_id)
            sql += " ORDER BY id DESC"
            cur.execute(sql, tuple(params))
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
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            sql = """
                UPDATE pending_questions
                SET status = 'ANSWERED', user_answer = %s, answered_at = %s
                WHERE id = %s
            """
            params: list = [answer, now, question_id]
            if user_id:
                sql += " AND user_id = %s"
                params.append(user_id)
            cur.execute(sql, tuple(params))
            return cur.rowcount > 0

    def get_pending_question_text(self, question_id: int, user_id: str) -> Optional[str]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT question_text FROM pending_questions WHERE id = %s AND user_id = %s", (question_id, user_id))
            row = cur.fetchone()
        return row["question_text"] if row else None
