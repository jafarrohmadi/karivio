"""In-memory fakes for the tracker ports."""
from tests.unit.auth.fakes import FakeActivity  # noqa: F401  (re-exported)


class FakeQABank:
    def __init__(self):
        self.rows, self.pending_rows, self.next_id = [], [], 1

    def list(self, user_id):
        return [r for r in self.rows if r["user_id"] == user_id]

    def pending(self, user_id, status):
        return [p for p in self.pending_rows if p["user_id"] == user_id and p["status"] == status]

    def add(self, user_id, question, answer, category):
        row = {"id": self.next_id, "user_id": user_id, "question": question, "answer": answer, "category": category}
        self.next_id += 1
        self.rows.append(row)
        return row["id"]

    def _own(self, user_id, qa_id):
        return next((r for r in self.rows if r["id"] == qa_id and r["user_id"] == user_id), None)

    def update(self, user_id, qa_id, question, answer, category):
        row = self._own(user_id, qa_id)
        if row:
            row.update(question=question, answer=answer, category=category)
        return bool(row)

    def delete(self, user_id, qa_id):
        row = self._own(user_id, qa_id)
        if row:
            self.rows.remove(row)
        return bool(row)

    def _pending(self, user_id, question_id):
        return next((p for p in self.pending_rows if p["id"] == question_id and p["user_id"] == user_id), None)

    def answer_pending(self, user_id, question_id, answer):
        p = self._pending(user_id, question_id)
        if p:
            p.update(status="ANSWERED", user_answer=answer)
        return bool(p)

    def pending_text(self, user_id, question_id):
        p = self._pending(user_id, question_id)
        return p["question_text"] if p else None


class FakeApplications:
    def __init__(self, rows=()):
        self.rows, self.status_updates, self.recorded = list(rows), [], []

    def list(self, user_id, limit, platform, status, search):
        jobs = [r for r in self.rows if r["user_id"] == user_id][:limit]
        return {"total": len(jobs), "jobs": jobs}

    def counts(self, user_id):
        return {"platform_counts": {"JobStreet": len(self.rows)}, "status_counts": {}}

    def all(self, user_id):
        return [r for r in self.rows if r["user_id"] == user_id]

    def find_duplicate(self, user_id, job_id, url, title, company):
        for r in self.rows:
            if r["user_id"] == user_id and (r["job_id"] == job_id or (r["title"].lower(), r["company"].lower()) == (title.lower(), company.lower())):
                return {"job_id": r["job_id"], "title": r["title"], "company": r["company"], "status": r["status"]}
        return None

    def record(self, user_id, **fields):
        self.recorded.append({**fields, "user_id": user_id})
        self.rows.append({"user_id": user_id, "notes": "", "status": "APPLIED", **fields})
        return fields["job_id"]

    def _own(self, user_id, job_id):
        return next((r for r in self.rows if r["job_id"] == job_id and r["user_id"] == user_id), None)

    def update_details(self, user_id, job_id, updates):
        row = self._own(user_id, job_id)
        if row:
            row.update(updates)
        return bool(row)

    def update_status(self, user_id, job_id, status, notes, interview_date):
        self.status_updates.append((user_id, job_id, status, notes, interview_date))

    def delete(self, user_id, job_id):
        row = self._own(user_id, job_id)
        if row:
            self.rows.remove(row)
        return bool(row)

    def get(self, user_id, job_id):
        return self._own(user_id, job_id)


class FakeProfiles:
    def __init__(self, profile=None):
        self.profile, self.calls = profile if profile is not None else {"personal_info": {"full_name": "Budi"}}, []

    def load(self, user, vault_key=None):
        self.calls.append((user["id"], vault_key))
        return dict(self.profile)


class FakeDrafter:
    def __init__(self):
        self.calls = []

    def draft(self, question, options, profile, api_key, user_id):
        self.calls.append((question, options, api_key, user_id))
        return {"draft_answer": "Jawaban draf"}


class FakeTemplates:
    def generate(self, job, profile):
        return {"wa": f"Follow up {job['company']}"}


class FakeAnalyzer:
    """Returns canned parse/reply results and records what the use case passed in."""

    def __init__(self, parsed=None, detected=1):
        self.parsed = parsed or {"status": "INTERVIEW", "status_label": "Undangan Interview / Tes", "date": "2026-01-12",
                                 "time": "10:00", "meeting_link": "https://zoom.us/j/1", "company": "PT Maju", "role": "Staff"}
        self.detected, self.reply_calls = detected, []

    def parse(self, raw_text, subject, company_hint, role_hint):
        return dict(self.parsed)

    def reply(self, raw_text, profile, parsed, qa_list, user_id, tier, gemini_api_key):
        self.reply_calls.append({"profile": profile, "qa": qa_list, "tier": tier, "key": gemini_api_key})
        return {"detected_questions": self.detected, "reply_text": "Balasan", "ai_powered": False}
