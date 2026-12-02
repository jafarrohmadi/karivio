"""
infrastructure/adapters/tracker.py
Adapters for the tracker ports: SQL repositories plus profile, AI and HR-message helpers.
"""
from typing import Any, Dict, List, Mapping, Optional

from services.hr_message import build_hr_questionnaire_reply, parse_hr_message


class SqlQABank:
    def __init__(self, qa):
        self._qa = qa

    def list(self, user_id: str) -> List[Dict[str, Any]]:
        return self._qa.get_qa_list(user_id=user_id)

    def pending(self, user_id: str, status: str) -> List[Dict[str, Any]]:
        return self._qa.get_pending_questions(status=status, user_id=user_id)

    def add(self, user_id: str, question: str, answer: str, category: str) -> int:
        return self._qa.add_qa(question=question, answer=answer, category=category, user_id=user_id)

    def update(self, user_id: str, qa_id: int, question: str, answer: str, category: str) -> bool:
        return self._qa.update_qa(qa_id=qa_id, question=question, answer=answer, category=category, user_id=user_id)

    def delete(self, user_id: str, qa_id: int) -> bool:
        return self._qa.delete_qa(qa_id, user_id=user_id)

    def answer_pending(self, user_id: str, question_id: int, answer: str) -> bool:
        return self._qa.answer_question(question_id, answer, user_id=user_id)

    def pending_text(self, user_id: str, question_id: int) -> Optional[str]:
        return self._qa.get_pending_question_text(question_id, user_id)


class SqlApplications:
    def __init__(self, applications):
        self._apps = applications

    def list(self, user_id, limit, platform, status, search) -> Dict[str, Any]:
        return self._apps.get_applications(limit=limit, platform=platform, status=status, search=search, user_id=user_id)

    def counts(self, user_id: str) -> Dict[str, Dict[str, int]]:
        return self._apps.get_application_counts(user_id)

    def all(self, user_id: str) -> List[Dict[str, Any]]:
        return self._apps.get_all_applications(user_id=user_id)

    def find_duplicate(self, user_id, job_id, url, title, company) -> Optional[Dict[str, Any]]:
        return self._apps.has_applied_job(user_id=user_id, job_id=job_id, url=url, title=title, company=company)

    def record(self, user_id: str, **fields: Any) -> str:
        return self._apps.record_application(user_id=user_id, **fields)

    def update_details(self, user_id: str, job_id: str, updates: Mapping[str, Any]) -> bool:
        return self._apps.update_application_details(job_id, dict(updates), user_id=user_id)

    def update_status(self, user_id, job_id, status, notes, interview_date) -> None:
        self._apps.update_application_status(job_id=job_id, status=status, notes=notes, interview_date=interview_date, user_id=user_id)

    def delete(self, user_id: str, job_id: str) -> bool:
        return self._apps.delete_application(job_id, user_id=user_id)

    def get(self, user_id: str, job_id: str) -> Optional[Dict[str, Any]]:
        return self._apps.get_application_by_job_id(job_id, user_id)


class DecryptingCandidateProfiles:
    """Loads the profile through the vault-aware reader, falling back to the stored record."""

    def __init__(self, profiles):
        self._profiles = profiles

    def load(self, user: Mapping[str, Any], vault_key: Optional[str] = None) -> Dict[str, Any]:
        from core.deps import get_profile_data
        profile = get_profile_data(user=dict(user), vault_key=vault_key)
        return profile or self._profiles.get_candidate_profile(user["id"]) or {}


class GeminiAnswerDrafter:
    def draft(self, question, options, profile, api_key, user_id) -> Dict[str, Any]:
        from core.ai_drafter import generate_ai_draft_answer
        return generate_ai_draft_answer(question, options=options, profile=profile, api_key=api_key, user_id=user_id)


class FollowupTemplateGenerator:
    def generate(self, job: Dict[str, Any], profile: Dict[str, Any]) -> Any:
        from core.ai_drafter import generate_followup_templates
        return generate_followup_templates(job, profile)


class HrMessageServices:
    """services.hr_message behind the HrMessageAnalyzer port."""

    def parse(self, raw_text, subject, company_hint, role_hint) -> Dict[str, Any]:
        return parse_hr_message(raw_text, subject=subject, company_hint=company_hint, role_hint=role_hint)

    def reply(self, raw_text, profile, parsed, qa_list, user_id, tier, gemini_api_key) -> Dict[str, Any]:
        return build_hr_questionnaire_reply(
            raw_text, profile, parsed, qa_list, user_id=user_id, tier=tier, gemini_api_key=gemini_api_key
        )
