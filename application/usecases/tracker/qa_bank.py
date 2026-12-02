"""
application/usecases/tracker/qa_bank.py
The user's reusable answers and the recruiter questions waiting for confirmation.
"""
from typing import Any, Dict, List

from application.interfaces.common import ActivityLog
from application.interfaces.tracker import QABankRepository
from domain.exceptions import NotFoundError, ValidationFailedError

PENDING, ANSWERED = "PENDING", "ANSWERED"
CONFIRMED_CATEGORY = "Konfirmasi Rekruter"


def _require_question_and_answer(question: str, answer: str) -> None:
    if not question or not answer:
        raise ValidationFailedError("Pertanyaan dan jawaban wajib diisi.")


class ListQuestions:
    def __init__(self, qa: QABankRepository):
        self._qa = qa

    def execute(self, user_id: str) -> Dict[str, Any]:
        questions = self._qa.list(user_id)
        return {
            "questions": questions,
            "pending": self._qa.pending(user_id, PENDING),
            "answered": self._qa.pending(user_id, ANSWERED),
            "total": len(questions),
        }


class CreateQuestion:
    def __init__(self, qa: QABankRepository, activity: ActivityLog):
        self._qa, self._activity = qa, activity

    def execute(self, user_id: str, question: str, answer: str, category: str) -> int:
        question, answer, category = question.strip(), answer.strip(), category.strip()
        _require_question_and_answer(question, answer)
        new_id = self._qa.add(user_id, question, answer, category)
        self._activity.record("user", "QA_ADD", f"Jawaban baku baru ditambahkan oleh user {user_id}: '{question}'", user_id=user_id)
        return new_id


class UpdateQuestion:
    def __init__(self, qa: QABankRepository, activity: ActivityLog):
        self._qa, self._activity = qa, activity

    def execute(self, user_id: str, qa_id: int, question: str, answer: str, category: str) -> None:
        question, answer, category = question.strip(), answer.strip(), category.strip()
        _require_question_and_answer(question, answer)
        if not self._qa.update(user_id, qa_id, question, answer, category):
            raise NotFoundError("Data jawaban tidak ditemukan.")
        self._activity.record("user", "QA_UPDATE", f"Jawaban baku #{qa_id} diperbarui: '{question}'", user_id=user_id)


class DeleteQuestion:
    def __init__(self, qa: QABankRepository):
        self._qa = qa

    def execute(self, user_id: str, qa_id: int) -> None:
        if not self._qa.delete(user_id, qa_id):
            raise NotFoundError("Data jawaban tidak ditemukan.")


class ListPendingQuestions:
    def __init__(self, qa: QABankRepository):
        self._qa = qa

    def execute(self, user_id: str) -> List[Dict[str, Any]]:
        return self._qa.pending(user_id, PENDING)


class AnswerPendingQuestion:
    """Answers a recruiter question and keeps the answer in the bank for later applications."""

    def __init__(self, qa: QABankRepository, activity: ActivityLog):
        self._qa, self._activity = qa, activity

    def execute(self, user_id: str, question_id: int, answer: str) -> None:
        answer = answer.strip()
        if not answer:
            raise ValidationFailedError("Jawaban tidak boleh kosong.")
        if not self._qa.answer_pending(user_id, question_id, answer):
            raise NotFoundError("Pertanyaan tidak ditemukan.")
        text = self._qa.pending_text(user_id, question_id)
        if text:
            self._qa.add(user_id, text, answer, CONFIRMED_CATEGORY)
        self._activity.record("user", "QUESTION_ANSWERED", f"Pertanyaan rekruter #{question_id} dikonfirmasi oleh pengguna.", user_id=user_id)
