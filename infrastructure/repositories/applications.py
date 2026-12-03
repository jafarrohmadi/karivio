"""
repositories/applications.py
Job application tracker (CRM).
SQL lives here; handlers and use cases call these methods instead of writing queries.

An application belongs to a person: the key is (user_id, job_id), because job ids come from the portals and
two people applying to the same posting must not touch each other's rows. Every method that reads or changes
rows requires the owner (see `require_owner`), so a forgotten id fails instead of reaching other people's data.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from infrastructure.repositories import require_owner

# A later stage is never replaced by "APPLIED" / "DRAFT" when the same posting is recorded again.
ADVANCED_STATUSES = ("INTERVIEW", "OFFER", "OFFERING", "REVIEWED", "SCREENING")


class ApplicationRepository:
    def __init__(self, db):
        self.db = db

    def get_applications(self, limit: int = 100, platform: Optional[str] = None, status: Optional[str] = None, search: Optional[str] = None, user_id: Optional[str] = None) -> Dict[str, Any]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) as total FROM applied_jobs WHERE user_id = %s", (user_id,))
            total = cur.fetchone()["total"]

            query = "SELECT * FROM applied_jobs WHERE user_id = %s"
            params: List[Any] = [user_id]

            if platform and platform.lower() != "all":
                query += " AND LOWER(platform) = LOWER(%s)"
                params.append(platform)

            if status and status.lower() != "all":
                if status == "REVIEWED":
                    query += " AND (status = 'REVIEWED' OR status = 'SCREENING')"
                elif status == "OFFER":
                    query += " AND (status = 'OFFER' OR status = 'OFFERING')"
                else:
                    query += " AND status = %s"
                    params.append(status)

            if search:
                query += " AND (title ILIKE %s OR company ILIKE %s OR location ILIKE %s OR notes ILIKE %s)"
                wildcard = f"%{search}%"
                params.extend([wildcard, wildcard, wildcard, wildcard])

            query += " ORDER BY applied_at DESC LIMIT %s"
            params.append(limit)
            cur.execute(query, params)
            rows = cur.fetchall()
            return {"total": total, "jobs": rows}

    def get_all_applications(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM applied_jobs WHERE user_id = %s ORDER BY applied_at DESC", (user_id,))
            return [dict(r) for r in cur.fetchall()]

    def has_applied_job(self, user_id: str, job_id: str = "", url: str = "", title: str = "", company: str = "") -> Optional[Dict[str, Any]]:
        """Cek apakah user sudah pernah melamar lowongan ini (berdasarkan job_id, URL bersih, atau pasangan posisi+perusahaan)."""
        user_id = require_owner(user_id)
        clean_jid = (job_id or "").strip()
        clean_url = (url or "").split("?")[0].rstrip("/").strip().lower()
        clean_title = (title or "").strip().lower()
        clean_company = (company or "").strip().lower()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            if clean_jid:
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND job_id = %s LIMIT 1",
                    (user_id, clean_jid),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
            if clean_url and len(clean_url) > 12:
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND LOWER(RTRIM(SPLIT_PART(COALESCE(url, ''), CHR(63), 1), '/')) = %s LIMIT 1",
                    (user_id, clean_url),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
            if clean_title and clean_company and clean_company not in ("anonim", "perusahaan", "-"):
                cur.execute(
                    "SELECT job_id, title, company, status, applied_at FROM applied_jobs WHERE user_id = %s AND LOWER(TRIM(title)) = %s AND LOWER(TRIM(company)) = %s LIMIT 1",
                    (user_id, clean_title, clean_company),
                )
                hit = cur.fetchone()
                if hit:
                    return dict(hit)
        return None

    def record_application(self, job_id: str, platform: str, title: str, company: str, location: str, url: str, status: str = "APPLIED", notes: str = "", salary_range: str = "", user_id: str = ""):
        user_id = require_owner(user_id)
        job_id = (job_id or "").strip()
        if not job_id or len(job_id) > 100:
            raise ValueError("job_id must be 1 to 100 characters")
        now = datetime.now().isoformat()
        plat_norm = "JobStreet" if (platform or "").strip().lower() == "jobstreet" else (platform or "JobStreet").strip()
        clean_title = (title or "").strip()
        clean_company = (company or "").strip()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT job_id, status FROM applied_jobs WHERE user_id = %s AND LOWER(TRIM(title)) = LOWER(TRIM(%s)) AND LOWER(TRIM(company)) = LOWER(TRIM(%s)) ORDER BY applied_at DESC LIMIT 1",
                (user_id, clean_title, clean_company)
            )
            existing = cur.fetchone()
            if existing:
                existing_id = existing["job_id"]
                keep_status = existing["status"] if existing["status"] in ADVANCED_STATUSES and status in ("APPLIED", "DRAFT") else status
                cur.execute("""
                    UPDATE applied_jobs SET
                        platform = %s,
                        location = COALESCE(NULLIF(%s, ''), location),
                        salary_range = COALESCE(NULLIF(%s, ''), salary_range),
                        url = COALESCE(NULLIF(%s, ''), url),
                        status = %s,
                        notes = COALESCE(NULLIF(%s, ''), notes),
                        applied_at = %s,
                        updated_at = %s
                    WHERE job_id = %s AND user_id = %s
                """, (plat_norm, location, salary_range, url, keep_status, notes, now, now, existing_id, user_id))
                return existing_id
            # The conflict target is (user_id, job_id): only this person's own row can conflict, and it is
            # updated. Another person with the same portal job id has an unrelated row.
            cur.execute("""
                INSERT INTO applied_jobs (
                    job_id, platform, title, company, location, salary_range, url, status, notes, user_id, applied_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (user_id, job_id) DO UPDATE SET
                    platform = EXCLUDED.platform,
                    title = EXCLUDED.title,
                    company = EXCLUDED.company,
                    location = EXCLUDED.location,
                    salary_range = EXCLUDED.salary_range,
                    url = EXCLUDED.url,
                    status = CASE
                        WHEN applied_jobs.status IN ('INTERVIEW', 'OFFER', 'OFFERING', 'REVIEWED', 'SCREENING')
                             AND EXCLUDED.status IN ('APPLIED', 'DRAFT') THEN applied_jobs.status
                        ELSE EXCLUDED.status END,
                    notes = EXCLUDED.notes,
                    updated_at = EXCLUDED.updated_at
            """, (job_id, plat_norm, clean_title, clean_company, location, salary_range, url, status, notes, user_id, now, now))
            return job_id

    def update_application_status(self, job_id: str, status: str, notes: Optional[str] = None, interview_date: Optional[str] = None, user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            query = "UPDATE applied_jobs SET status = %s, updated_at = %s"
            params: List[Any] = [status, now]
            if notes is not None:
                query += ", notes = %s"
                params.append(notes)
            if interview_date is not None:
                query += ", interview_date = %s"
                params.append(interview_date)
            query += " WHERE job_id = %s AND user_id = %s"
            params.extend([job_id, user_id])
            cur.execute(query, params)
            return cur.rowcount > 0

    def update_application_details(self, job_id: str, updates: Dict[str, Any], user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        now = datetime.now().isoformat()
        allowed_cols = ["status", "notes", "interview_date", "recruiter_name", "recruiter_contact", "salary_range", "location", "company", "title", "url"]
        set_clauses = ["updated_at = %s"]
        params: List[Any] = [now]
        for col in allowed_cols:
            if col in updates and updates[col] is not None:
                set_clauses.append(f"{col} = %s")
                params.append(str(updates[col]))
        params.extend([job_id, user_id])
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(f"UPDATE applied_jobs SET {', '.join(set_clauses)} WHERE job_id = %s AND user_id = %s", params)
            return cur.rowcount > 0

    def delete_application(self, job_id: str, user_id: Optional[str] = None) -> bool:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM applied_jobs WHERE job_id = %s AND user_id = %s", (job_id, user_id))
            return cur.rowcount > 0

    def get_today_applied_count(self, user_id: Optional[str] = None) -> int:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) as count FROM applied_jobs WHERE applied_at >= CURRENT_DATE AND user_id = %s", (user_id,))
            return cur.fetchone()["count"]

    def get_application_counts(self, user_id: str) -> Dict[str, Dict[str, int]]:
        """Count a user's applications grouped by platform and by status."""
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT platform, COUNT(*) AS count FROM applied_jobs WHERE user_id = %s GROUP BY platform", (user_id,))
            by_platform = {r["platform"]: r["count"] for r in cur.fetchall()}
            cur.execute("SELECT status, COUNT(*) AS count FROM applied_jobs WHERE user_id = %s GROUP BY status", (user_id,))
            by_status = {r["status"]: r["count"] for r in cur.fetchall()}
        return {"platform_counts": by_platform, "status_counts": by_status}

    def get_application_by_job_id(self, job_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM applied_jobs WHERE job_id = %s AND user_id = %s", (job_id, user_id))
            row = cur.fetchone()
        return dict(row) if row else None

    def get_today_applied_by_platform(self, user_id: str) -> Dict[str, int]:
        """Today's application count per lower-cased platform name."""
        user_id = require_owner(user_id)
        with self.db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT LOWER(COALESCE(platform, '')) AS plat, COUNT(*) AS cnt FROM applied_jobs "
                "WHERE user_id = %s AND applied_at >= CURRENT_DATE GROUP BY LOWER(COALESCE(platform, ''))",
                (user_id,),
            )
            return {r["plat"]: int(r["cnt"]) for r in cur.fetchall()}
