"""
application/usecases/forms/interview.py
AI interview practice: STAR questions for a role, and feedback on a practice answer.
"""
from typing import Any, Dict, Mapping

from application.interfaces.forms import AiKeys, DocumentProfiles, InterviewEngine
from domain.entitlements import ensure_feature, get_tier_policy
from domain.exceptions import ValidationFailedError


class GenerateInterviewPrep:
    def __init__(self, profiles: DocumentProfiles, engine: InterviewEngine, keys: AiKeys):
        self._profiles, self._engine, self._keys = profiles, engine, keys

    def execute(self, user: Mapping[str, Any], role: str, company: str, job_description: str, interview_stage: str) -> Dict[str, Any]:
        policy = ensure_feature(get_tier_policy(user), "can_interview_ai", "Latihan Interview AI (STAR)")
        key = self._keys.gemini_key() if policy.get("can_gemini_ai") else ""
        data = self._engine.generate(self._profiles.stored(user), role.strip(), company.strip(), job_description.strip(),
                                     (interview_stage or "HR & User").strip(), key)
        return {"status": "ok", **data}


class EvaluateInterviewAnswer:
    def __init__(self, profiles: DocumentProfiles, engine: InterviewEngine, keys: AiKeys):
        self._profiles, self._engine, self._keys = profiles, engine, keys

    def execute(self, user: Mapping[str, Any], question: str, user_answer: str, role: str, company: str) -> Dict[str, Any]:
        policy = ensure_feature(get_tier_policy(user), "can_interview_ai", "Evaluasi Jawaban Interview AI")
        profile = self._profiles.stored(user)
        answer = (user_answer or "").strip()
        if not answer:
            raise ValidationFailedError("Jawaban latihan belum diisi.")
        key = self._keys.gemini_key() if policy.get("can_gemini_ai") else ""
        result = self._engine.evaluate((question or "").strip(), answer, (role or "").strip(), (company or "").strip(), profile, key)
        return {"status": "ok", **result}
