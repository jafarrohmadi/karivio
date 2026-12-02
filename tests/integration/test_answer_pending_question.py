"""
Answering a recruiter question through the real use case and database.

The bank already treats entries with the same question text as one (case and spacing ignored), so
answering again is idempotent. These tests lock that in.
"""
import pytest

from core.container import answer_pending_question_usecase
from domain.exceptions import NotFoundError, ValidationFailedError


def _pending(db, user_id, text):
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO pending_questions (platform, question_text, user_id, created_at) "
            "VALUES ('jobstreet', %s, %s, NOW()) RETURNING id",
            (text, user_id),
        )
        return cur.fetchone()["id"]


def _bank(db, user_id, text):
    wanted = text.strip().lower()
    return [
        (row["category"], row["answer"])
        for row in db.qa.get_qa_list(user_id=user_id)
        if row["question"].strip().lower() == wanted
    ]


def test_answering_repeatedly_leaves_one_bank_entry_with_the_latest_answer(db, uid):
    pid = _pending(db, uid, "Bersedia lembur")
    usecase = answer_pending_question_usecase()
    for answer in ("Bisa", "Bisa", "Bisa, maksimal 2 jam"):  # first answer, double click, changed mind
        usecase.execute(uid, pid, answer)
    assert _bank(db, uid, "Bersedia lembur") == [("Konfirmasi Rekruter", "Bisa, maksimal 2 jam")]
    answered = db.qa.get_pending_questions(status="ANSWERED", user_id=uid)
    assert answered[0]["user_answer"] == "Bisa, maksimal 2 jam"


def test_the_same_question_in_another_application_reuses_the_entry(db, uid):
    first = _pending(db, uid, "Bersedia lembur")
    second = _pending(db, uid, "  BERSEDIA LEMBUR  ")
    usecase = answer_pending_question_usecase()
    usecase.execute(uid, first, "Ya")
    usecase.execute(uid, second, "Tidak")
    assert _bank(db, uid, "Bersedia lembur") == [("Konfirmasi Rekruter", "Tidak")]


def test_a_confirmed_answer_replaces_the_users_manual_answer_to_the_same_question(db, uid):
    db.qa.add_qa("Bersedia lembur", "Jawaban manual", category="Umum", user_id=uid)
    answer_pending_question_usecase().execute(uid, _pending(db, uid, "Bersedia lembur"), "Dari rekruter")
    # newest answer wins, and there is still exactly one entry
    assert _bank(db, uid, "Bersedia lembur") == [("Konfirmasi Rekruter", "Dari rekruter")]


def test_other_users_entries_are_never_touched(db, make_user):
    me, other = make_user(), make_user()
    db.qa.add_qa("Bersedia lembur", "Punya orang lain", category="Umum", user_id=other)
    answer_pending_question_usecase().execute(me, _pending(db, me, "Bersedia lembur"), "Punya saya")
    assert _bank(db, other, "Bersedia lembur") == [("Umum", "Punya orang lain")]
    assert _bank(db, me, "Bersedia lembur") == [("Konfirmasi Rekruter", "Punya saya")]


def test_empty_answers_and_foreign_questions_are_rejected(db, make_user):
    me, other = make_user(), make_user()
    pid = _pending(db, me, "Bersedia lembur")
    usecase = answer_pending_question_usecase()
    with pytest.raises(ValidationFailedError):
        usecase.execute(me, pid, "   ")
    with pytest.raises(NotFoundError):
        usecase.execute(other, pid, "Mau menimpa")
    assert _bank(db, me, "Bersedia lembur") == []
    assert _bank(db, other, "Bersedia lembur") == []
