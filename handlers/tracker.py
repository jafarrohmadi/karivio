#!/usr/bin/env python3
"""
handlers/tracker.py
Tracker controller: Q&A bank, application CRM, AI question drafter, HR-message sync, exports and the
admin-only seed endpoint. Rules live in domain/tracker.py, flows in application/usecases/tracker/.
"""
import csv
import os
import re
import tempfile
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from application.usecases.tracker.ai import DraftAnswer, SyncHrMessage, SyncHrMessageCommand
from application.usecases.tracker.applications import (
    CheckJobApplied,
    CreateApplication,
    CreateApplicationCommand,
    DeleteApplication,
    GetFollowupTemplates,
    ListAllApplications,
    ListApplications,
    UpdateApplicationDetails,
    UpdateApplicationStatus,
)
from application.usecases.tracker.qa_bank import (
    AnswerPendingQuestion,
    CreateQuestion,
    DeleteQuestion,
    ListPendingQuestions,
    ListQuestions,
    UpdateQuestion,
)
from core.authz import get_tier_policy, normalize_tier, require_user
from core.container import (
    answer_pending_question_usecase,
    check_job_applied_usecase,
    create_application_usecase,
    create_question_usecase,
    delete_application_usecase,
    delete_question_usecase,
    draft_answer_usecase,
    followup_templates_usecase,
    list_all_applications_usecase,
    list_applications_usecase,
    list_pending_questions_usecase,
    list_questions_usecase,
    sync_hr_message_usecase,
    update_application_details_usecase,
    update_application_status_usecase,
    update_question_usecase,
)
from core.deps import OUTPUT_DIR, get_active_vault_key, get_config_data, get_current_user
from core.recap_exporter import spreadsheet_safe
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from domain.exceptions import DomainError
from handlers.dependencies import require_admin
from handlers.error_mapping import http_error
from schemas.tracker import (
    AnswerRequest,
    ApplicationCreateRequest,
    DraftQuestionRequest,
    JobCheckRequest,
    QuestionRequest,
    StatusUpdateRequest,
    SyncHrMessageRequest,
)

router = APIRouter(tags=["tracker"])


# ---- Q&A bank -------------------------------------------------------------------------------

@router.get("/api/questions/all")
def api_get_all_questions(request: Request, usecase: ListQuestions = Depends(list_questions_usecase)):
    user = require_user(get_current_user(request))
    return {"status": "success", **usecase.execute(user["id"])}


@router.post("/api/questions/create")
def api_create_question(payload: QuestionRequest, request: Request, usecase: CreateQuestion = Depends(create_question_usecase)):
    user = require_user(get_current_user(request))
    try:
        new_id = usecase.execute(user["id"], payload.question, payload.answer, payload.category)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "id": new_id, "message": "Pertanyaan & jawaban berhasil ditambahkan ke database!"}


@router.put("/api/questions/{qa_id}")
@router.post("/api/questions/{qa_id}/update")
def api_update_question(qa_id: int, payload: QuestionRequest, request: Request, usecase: UpdateQuestion = Depends(update_question_usecase)):
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user["id"], qa_id, payload.question, payload.answer, payload.category)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "id": qa_id, "message": "Pertanyaan & jawaban berhasil diperbarui!"}


@router.delete("/api/questions/{qa_id}")
def api_delete_question(qa_id: int, request: Request, usecase: DeleteQuestion = Depends(delete_question_usecase)):
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user["id"], qa_id)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Jawaban berhasil dihapus dari bank database."}


@router.get("/api/questions/pending")
def api_get_pending_questions(request: Request, usecase: ListPendingQuestions = Depends(list_pending_questions_usecase)):
    user = require_user(get_current_user(request))
    questions = usecase.execute(user["id"])
    return {"total": len(questions), "questions": questions}


@router.post("/api/questions/{question_id}/answer")
@router.post("/api/questions/pending/{question_id}/answer")
def api_answer_question(
    question_id: int, payload: AnswerRequest, request: Request,
    usecase: AnswerPendingQuestion = Depends(answer_pending_question_usecase),
):
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user["id"], question_id, payload.answer)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Jawaban berhasil disimpan ke database dan bank formulir!"}


# ---- application CRM ------------------------------------------------------------------------

@router.get("/api/applications")
def api_get_applications(
    request: Request, limit: int = Query(200, ge=1, le=1000), platform: Optional[str] = None, status: Optional[str] = None,
    search: Optional[str] = None, usecase: ListApplications = Depends(list_applications_usecase),
):
    user = require_user(get_current_user(request))
    return usecase.execute(user["id"], limit, platform, status, search)


@router.post("/api/jobs/check-applied")
def api_check_job_applied(payload: JobCheckRequest, request: Request, usecase: CheckJobApplied = Depends(check_job_applied_usecase)):
    """Real-time check whether a job was already applied to (Chrome extension, Web Autopilot and mobile)."""
    user = require_user(get_current_user(request))
    existing = usecase.execute(user["id"], payload.job_id, payload.url, payload.title, payload.company)
    return {"status": "success", "already_applied": bool(existing), "existing": existing}


@router.post("/api/applications")
@router.post("/api/applications/create")
@router.post("/api/applications/manual")
def api_create_application(
    payload: ApplicationCreateRequest, request: Request,
    usecase: CreateApplication = Depends(create_application_usecase),
):
    user = require_user(get_current_user(request))
    result = usecase.execute(CreateApplicationCommand(
        user_id=user["id"],
        job_id=payload.job_id,
        title=payload.title,
        company=payload.company,
        platform=payload.platform,
        location=payload.location,
        salary_range=payload.salary_range,
        url=payload.url,
        status=payload.status,
        notes=payload.notes,
        allow_duplicate=bool(payload.allow_duplicate),
    ))
    if not result.created:
        return {
            "status": "duplicate",
            "already_applied": True,
            "job_id": result.job_id,
            "existing": result.existing,
            "message": f"Lowongan '{result.title}' di {result.company} sudah pernah Anda lamar sebelumnya — otomatis dilewati.",
        }
    return {"status": "success", "job_id": result.job_id, "message": "Lowongan baru berhasil ditambahkan ke CRM!"}


@router.patch("/api/applications/{job_id}")
@router.post("/api/applications/{job_id}/update")
def api_update_application_details(
    job_id: str, payload: dict, request: Request,
    usecase: UpdateApplicationDetails = Depends(update_application_details_usecase),
):
    # The body is a free-form set of columns to change, so it stays a plain dict.
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user["id"], job_id, payload)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Detail lamaran berhasil disimpan ke database!"}


@router.delete("/api/applications/{job_id}")
def api_delete_application(job_id: str, request: Request, usecase: DeleteApplication = Depends(delete_application_usecase)):
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user["id"], job_id)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Lowongan berhasil dihapus dari tracker."}


@router.post("/api/applications/{job_id}/status")
def api_update_status(
    job_id: str, payload: StatusUpdateRequest, request: Request,
    usecase: UpdateApplicationStatus = Depends(update_application_status_usecase),
):
    user = require_user(get_current_user(request))
    usecase.execute(user["id"], job_id, payload.status, payload.notes, payload.interview_date)
    return {"status": "success", "message": "Status lamaran berhasil diperbarui di database!"}


@router.get("/api/applications/{job_id}/followup")
def api_get_job_followup(job_id: str, request: Request, usecase: GetFollowupTemplates = Depends(followup_templates_usecase)):
    user = require_user(get_current_user(request))
    try:
        templates = usecase.execute(user, job_id)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "data": templates}


# ---- AI helpers -----------------------------------------------------------------------------

def _gemini_key_for_sync() -> str:
    """Gemini key from the environment first, then the saved AI settings."""
    key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if key:
        return key
    try:
        cfg = get_config_data() or {}
        return str((cfg.get("ai_settings") or {}).get("gemini_api_key") or cfg.get("gemini_api_key") or "").strip()
    except Exception:
        return ""


@router.post("/api/ai/draft-question")
def api_ai_draft_question(payload: DraftQuestionRequest, request: Request, usecase: DraftAnswer = Depends(draft_answer_usecase)):
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    check_endpoint_rate_limit(
        "ai_draft_question",
        user["id"],
        limit=15,
        window_sec=300,
        message="Batas permintaan AI sementara tercapai (maks 15x per 5 menit). Mohon tunggu sebentar.",
    )
    # Saved settings win over the environment here; only paid tiers get a key at all.
    api_key = ""
    if policy.get("can_gemini_ai"):
        api_key = get_config_data().get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    try:
        result = usecase.execute(user, payload.question, payload.options, api_key)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "draft": result.get("draft_answer") or result.get("suggested_answer", ""), "data": result}


@router.post("/api/tracker/sync-hr-message")
def api_sync_hr_message(payload: SyncHrMessageRequest, request: Request, usecase: SyncHrMessage = Depends(sync_hr_message_usecase)):
    """Sync an HR email/WhatsApp message into the Kanban + interview calendar and draft a reply."""
    user = require_user(get_current_user(request))
    check_endpoint_rate_limit(
        "sync_hr_message",
        user["id"],
        limit=10,
        window_sec=300,
        message="Batas sinkronisasi & AI balas HRD sementara tercapai (maks 10x per 5 menit). Mohon tunggu sebentar.",
    )
    try:
        result = usecase.execute(SyncHrMessageCommand(
            user=user,
            tier=normalize_tier(user.get("tier")),
            can_use_gemini=bool(get_tier_policy(user).get("can_gemini_ai")),
            vault_key=get_active_vault_key(user, request),
            raw_text=payload.raw_text,
            subject=payload.subject,
            company_hint=payload.company,
            role_hint=payload.role,
            birth_date=payload.birth_date,
            gemini_api_key=_gemini_key_for_sync(),
        ))
    except DomainError as exc:
        raise http_error(exc)
    return {
        "status": "ok",
        "action": result.action,
        "parsed": result.parsed,
        "job": result.job,
        "detected_questions": result.reply["detected_questions"],
        "reply_text": result.reply["reply_text"],
        "ai_powered": result.reply.get("ai_powered", False),
        "ai_provider": result.reply.get("ai_provider", "Profil & Q&A Bank"),
    }


# ---- admin seed and exports -----------------------------------------------------------------

# POST only: a GET would let a link or <img> trigger the destructive reset with an admin's Lax cookie.
@router.post("/api/seed")
def api_seed_database(request: Request, reset: bool = True):
    # OWASP A01: the destructive seed is admin-only
    require_admin(request, "Akses ditolak: Hanya Admin yang dapat menjalankan seed database.")
    from core.seed_db import seed_all
    return seed_all(reset=reset)


@router.get("/api/applications/export/excel")
def api_export_applications_excel(request: Request, usecase: ListAllApplications = Depends(list_all_applications_usecase)):
    from core.recap_exporter import generate_excel_recap
    user = require_user(get_current_user(request))
    excel_path = _private_export_path(".xlsx")
    generate_excel_recap(usecase.execute(user["id"]), candidate_name=user.get("full_name", "Kandidat"), output_path=excel_path)
    return FileResponse(
        excel_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=_export_download_name(user, "xlsx"),
        background=BackgroundTask(_remove_quietly, excel_path),
    )


@router.get("/api/applications/export/csv")
def api_export_applications_csv(request: Request, usecase: ListAllApplications = Depends(list_all_applications_usecase)):
    user = require_user(get_current_user(request))
    csv_path = _private_export_path(".csv")
    fields = ["job_id", "platform", "title", "company", "location", "salary_range", "status", "applied_at", "url"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for job in usecase.execute(user["id"]):
            writer.writerow({k: spreadsheet_safe(v) for k, v in job.items()})
    return FileResponse(
        csv_path, media_type="text/csv", filename=_export_download_name(user, "csv"),
        background=BackgroundTask(_remove_quietly, csv_path),
    )


def _private_export_path(suffix: str) -> str:
    """A random, per-request file: a name built from the user's full name let two users with the same
    name overwrite (and download) each other's export, and the files were never deleted."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    fd, path = tempfile.mkstemp(prefix="export_", suffix=suffix, dir=OUTPUT_DIR)
    os.close(fd)
    return path


def _export_download_name(user: dict, ext: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(user.get("full_name") or "Kandidat")).strip("_") or "Kandidat"
    return f"Rekap_Lamaran_{name[:40]}_{datetime.now().strftime('%Y%m%d')}.{ext}"


def _remove_quietly(path: str) -> None:
    try:
        os.remove(path)
    except OSError:
        pass
