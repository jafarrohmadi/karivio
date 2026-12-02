"""
repositories/profiles.py
Candidate profile persistence.
SQL lives here; handlers and use cases call these methods instead of writing queries.
"""
import json
from datetime import datetime
from typing import Any, Dict, Optional


class ProfileRepository:
    def __init__(self, db):
        self.db = db

    def get_candidate_profile(self, profile_id: str = "demo") -> Optional[Dict[str, Any]]:
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM candidate_profile WHERE id = %s", (profile_id,))
            row = cur.fetchone()
            if not row:
                return None
            data = dict(row)
            try:
                data["education"] = json.loads(data.get("education_json") or "[]")
                data["experiences"] = json.loads(data.get("experiences_json") or "[]")
                data["skills"] = json.loads(data.get("skills_json") or "[]")
                data["target_keywords"] = json.loads(data.get("target_keywords_json") or "[]")
                extra_pi = json.loads(data.get("personal_info_json") or "{}")
                if isinstance(extra_pi, dict):
                    data["personal_info_extra"] = extra_pi
            except Exception:
                pass
            return data

    def save_candidate_profile(self, profile_id: str, data: Dict[str, Any]):
        now = datetime.now().isoformat()
        p_info = data.get("personal_info", data) or {}
        full_name = p_info.get("full_name") or f"{p_info.get('first_name', '')} {p_info.get('last_name', '')}".strip()
        first_name = p_info.get("first_name", "")
        last_name = p_info.get("last_name", "")
        headline = p_info.get("headline", "")
        email = p_info.get("email", "")
        phone = p_info.get("phone", "")
        city = p_info.get("city", "Jakarta")
        country = p_info.get("country", "Indonesia")
        about = p_info.get("about", "")
        expected_salary = str(data.get("expected_salary") or p_info.get("expected_salary") or "8000000")

        edu_json = json.dumps(data.get("education", []), ensure_ascii=False)
        exp_json = json.dumps(data.get("experiences", []), ensure_ascii=False)
        skills_json = json.dumps(data.get("skills", []), ensure_ascii=False)
        keywords_json = json.dumps(data.get("target_keywords", []), ensure_ascii=False)
        personal_info_json = json.dumps(p_info, ensure_ascii=False)

        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO candidate_profile (
                    id, full_name, first_name, last_name, headline, email, phone, city, country,
                    about, expected_salary, education_json, experiences_json, skills_json,
                    target_keywords_json, personal_info_json, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO UPDATE SET
                    full_name = EXCLUDED.full_name,
                    first_name = EXCLUDED.first_name,
                    last_name = EXCLUDED.last_name,
                    headline = EXCLUDED.headline,
                    email = EXCLUDED.email,
                    phone = EXCLUDED.phone,
                    city = EXCLUDED.city,
                    country = EXCLUDED.country,
                    about = EXCLUDED.about,
                    expected_salary = EXCLUDED.expected_salary,
                    education_json = EXCLUDED.education_json,
                    experiences_json = EXCLUDED.experiences_json,
                    skills_json = EXCLUDED.skills_json,
                    target_keywords_json = EXCLUDED.target_keywords_json,
                    personal_info_json = EXCLUDED.personal_info_json,
                    updated_at = EXCLUDED.updated_at
            """, (
                profile_id, full_name, first_name, last_name, headline, email, phone, city, country,
                about, expected_salary, edu_json, exp_json, skills_json, keywords_json,
                personal_info_json, now, now
            ))
