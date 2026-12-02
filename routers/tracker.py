#!/usr/bin/env python3
"""
routers/tracker.py
Job application tracker (CRM), anti-duplicate checks, Q&A bank,
AI question drafter, Excel/CSV exports, and dev seed endpoint.
"""

import hmac
import os
import re
import time
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from core.authz import get_tier_policy, normalize_tier, require_user
from core.config import settings
from core.database import db
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from services.career_guard import CareerDomainError, validate_career_domain
from services.hr_message import build_hr_questionnaire_reply, parse_hr_message
from core.deps import (
    OUTPUT_DIR,
    get_active_vault_key,
    get_config_data,
    get_current_user,
    get_profile_data,
)

from schemas.tracker import AnswerRequest, ApplicationCreateRequest, DraftQuestionRequest, JobCheckRequest, QuestionRequest, StatusUpdateRequest, SyncHrMessageRequest
router = APIRouter(tags=["tracker"])


@router.get("/api/questions/all")
def api_get_all_questions(request: Request):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    questions = db.qa.get_qa_list(user_id=user_id)
    pending = db.qa.get_pending_questions(status="PENDING", user_id=user_id)
    answered = db.qa.get_pending_questions(status="ANSWERED", user_id=user_id)
    return {
        "status": "success",
        "questions": questions,
        "pending": pending,
        "answered": answered,
        "total": len(questions)
    }

@router.post("/api/questions/create")
def api_create_question(payload: QuestionRequest, request: Request):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    q_text = payload.question.strip()
    ans = payload.answer.strip()
    cat = payload.category.strip()
    if not q_text or not ans:
        raise HTTPException(status_code=400, detail="Pertanyaan dan jawaban wajib diisi.")
    
    new_id = db.qa.add_qa(question=q_text, answer=ans, category=cat, user_id=user_id)
    db.activity.log_activity(source="user", event_type="QA_ADD", message=f"Jawaban baku baru ditambahkan oleh user {user_id}: '{q_text}'", user_id=user_id)
    return {"status": "success", "id": new_id, "message": "Pertanyaan & jawaban berhasil ditambahkan ke database!"}

@router.put("/api/questions/{qa_id}")
@router.post("/api/questions/{qa_id}/update")
def api_update_question(qa_id: int, payload: QuestionRequest, request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    q_text = payload.question.strip()
    ans = payload.answer.strip()
    cat = payload.category.strip()
    if not q_text or not ans:
        raise HTTPException(status_code=400, detail="Pertanyaan dan jawaban wajib diisi.")
    success = db.qa.update_qa(qa_id=qa_id, question=q_text, answer=ans, category=cat, user_id=uid)
    if not success:
        raise HTTPException(status_code=404, detail="Data jawaban tidak ditemukan.")
    db.activity.log_activity(source="user", event_type="QA_UPDATE", message=f"Jawaban baku #{qa_id} diperbarui: '{q_text}'", user_id=uid)
    return {"status": "success", "id": qa_id, "message": "Pertanyaan & jawaban berhasil diperbarui!"}

@router.delete("/api/questions/{qa_id}")
def api_delete_question(qa_id: int, request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    success = db.qa.delete_qa(qa_id, user_id=uid)
    if not success:
        raise HTTPException(status_code=404, detail="Data jawaban tidak ditemukan.")
    return {"status": "success", "message": "Jawaban berhasil dihapus dari bank database."}

@router.get("/api/questions/pending")
def api_get_pending_questions(request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    questions = db.qa.get_pending_questions(status="PENDING", user_id=uid)
    return {"total": len(questions), "questions": questions}

@router.post("/api/questions/{question_id}/answer")
@router.post("/api/questions/pending/{question_id}/answer")
def api_answer_question(question_id: int, payload: AnswerRequest, request: Request):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    user_answer = payload.answer.strip()
    if not user_answer:
        raise HTTPException(status_code=400, detail="Jawaban tidak boleh kosong.")

    success = db.qa.answer_question(question_id, user_answer, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Pertanyaan tidak ditemukan.")

    # Simpan pertanyaan ke bank jawaban otomatis agar lamaran berikutnya terjawab otomatis
    q_txt = db.qa.get_pending_question_text(question_id, user_id)
    if q_txt:
        db.qa.add_qa(question=q_txt, answer=user_answer, category="Konfirmasi Rekruter", user_id=user_id)

    db.activity.log_activity(source="user", event_type="QUESTION_ANSWERED", message=f"Pertanyaan rekruter #{question_id} dikonfirmasi oleh pengguna.", user_id=user_id)
    return {"status": "success", "message": "Jawaban berhasil disimpan ke database dan bank formulir!"}

# ==============================================================================
# Feature 5: CRM Tracker API (Database-Driven & Multi-Tenant Isolated)
# ==============================================================================

@router.get("/api/applications")
def api_get_applications(request: Request, limit: int = 200, platform: Optional[str] = None, status: Optional[str] = None, search: Optional[str] = None):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    res = db.applications.get_applications(limit=limit, platform=platform, status=status, search=search, user_id=user_id)
    res.update(db.applications.get_application_counts(user_id))
    return res

@router.post("/api/jobs/check-applied")
def api_check_job_applied(payload: JobCheckRequest, request: Request):
    """Cek real-time apakah lowongan sudah pernah dilamar (dipakai Ekstensi Chrome, Web Autopilot, & Mobile)."""
    user = require_user(get_current_user(request))
    existing = db.applications.has_applied_job(
        user_id=user["id"],
        job_id=payload.job_id,
        url=payload.url,
        title=payload.title,
        company=payload.company,
    )
    return {
        "status": "success",
        "already_applied": bool(existing),
        "existing": existing,
    }

@router.post("/api/applications")
@router.post("/api/applications/create")
@router.post("/api/applications/manual")
def api_create_application(payload: ApplicationCreateRequest, request: Request):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    title = payload.title.strip() or "Lowongan Pekerjaan"
    company = payload.company.strip() or "Perusahaan"
    platform = payload.platform.strip()
    location = payload.location.strip()
    salary_range = payload.salary_range.strip()
    url = payload.url.strip() or f"https://id.jobstreet.com/job-{int(time.time())}"
    status = payload.status.strip()
    notes = payload.notes.strip()
    job_id = payload.job_id or f"app-{int(time.time()*1000)}"

    existing = db.applications.has_applied_job(
        user_id=user_id,
        job_id=payload.job_id,
        url=payload.url,
        title=title,
        company=company,
    )
    if existing and not payload.allow_duplicate:
        return {
            "status": "duplicate",
            "already_applied": True,
            "job_id": existing.get("job_id", job_id),
            "existing": existing,
            "message": f"Lowongan '{title}' di {company} sudah pernah Anda lamar sebelumnya — otomatis dilewati.",
        }

    db.applications.record_application(
        job_id=job_id,
        platform=platform,
        title=title,
        company=company,
        location=location,
        url=url,
        status=status,
        notes=notes,
        salary_range=salary_range,
        user_id=user_id
    )
    source = "extension" if "ext_" in job_id else "user"
    db.activity.log_activity(source=source, event_type="APPLY_RECORDED", message=f"Lamaran dicatat: {title} di {company} ({platform}) oleh user {user_id}", user_id=user_id)
    return {"status": "success", "job_id": job_id, "message": "Lowongan baru berhasil ditambahkan ke CRM!"}

@router.patch("/api/applications/{job_id}")
@router.post("/api/applications/{job_id}/update")
def api_update_application_details(job_id: str, payload: dict, request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    success = db.applications.update_application_details(job_id, payload, user_id=uid)
    if not success:
        raise HTTPException(status_code=404, detail="Data lamaran tidak ditemukan.")
    db.activity.log_activity(source="user", event_type="UPDATE_DETAILS", message=f"Detail lowongan {job_id} berhasil diperbarui.", user_id=uid)
    return {"status": "success", "message": "Detail lamaran berhasil disimpan ke database!"}

@router.delete("/api/applications/{job_id}")
def api_delete_application(job_id: str, request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    success = db.applications.delete_application(job_id, user_id=uid)
    if not success:
        raise HTTPException(status_code=404, detail="Data lamaran tidak ditemukan.")
    db.activity.log_activity(source="user", event_type="DELETE_JOB", message=f"Lowongan ID #{job_id} dihapus dari CRM.", user_id=uid)
    return {"status": "success", "message": "Lowongan berhasil dihapus dari tracker."}

@router.post("/api/applications/{job_id}/status")
def api_update_status(job_id: str, payload: StatusUpdateRequest, request: Request):
    user = require_user(get_current_user(request))
    uid = user["id"]
    new_status = payload.status or "APPLIED"
    notes = payload.notes
    interview_date = payload.interview_date
    db.applications.update_application_status(job_id=job_id, status=new_status, notes=notes, interview_date=interview_date, user_id=uid)
    return {"status": "success", "message": "Status lamaran berhasil diperbarui di database!"}


def _resolve_gemini_key() -> str:
    """Gemini key from the environment first, then the saved AI settings."""
    key = (os.environ.get("GEMINI_API_KEY") or "").strip()
    if key:
        return key
    try:
        cfg = get_config_data() or {}
        return str((cfg.get("ai_settings") or {}).get("gemini_api_key") or cfg.get("gemini_api_key") or "").strip()
    except Exception:
        return ""


def _check_career_domain_or_raise(text: str, allow_short_screening: bool = False):
    try:
        validate_career_domain(text, allow_short_screening=allow_short_screening)
    except CareerDomainError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post("/api/ai/draft-question")
def api_ai_draft_question(payload: DraftQuestionRequest, request: Request):
    from core.ai_drafter import generate_ai_draft_answer
    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    uid = user["id"]
    check_endpoint_rate_limit(
        "ai_draft_question",
        uid,
        limit=15,
        window_sec=300,
        message="Batas permintaan AI sementara tercapai (maks 15x per 5 menit). Mohon tunggu sebentar.",
    )
    question = payload.question.strip()[:600]
    options = payload.options or []
    if not question:
        raise HTTPException(status_code=400, detail="Pertanyaan tidak boleh kosong.")
    _check_career_domain_or_raise(question, allow_short_screening=True)
    
    prof = get_profile_data(user=user)
    cfg = get_config_data()
    gemini_key = (cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")) if policy.get("can_gemini_ai") else ""

    result = generate_ai_draft_answer(question, options=options, profile=prof, api_key=gemini_key, user_id=uid)
    draft_val = result.get("draft_answer") or result.get("suggested_answer", "")
    return {
        "status": "success",
        "draft": draft_val,
        "data": result
    }

@router.post("/api/tracker/sync-hr-message")
def api_sync_hr_message(payload: SyncHrMessageRequest, request: Request):
    """Fitur #4 + Auto-Jawab Chat HRD: Sync Email/WA HRD -> Kanban, Kalender Interview & draf balasan otomatis."""
    import re
    import uuid

    user = require_user(get_current_user(request))
    uid = user["id"]
    check_endpoint_rate_limit(
        "sync_hr_message",
        uid,
        limit=10,
        window_sec=300,
        message="Batas sinkronisasi & AI balas HRD sementara tercapai (maks 10x per 5 menit). Mohon tunggu sebentar.",
    )
    raw_text = (payload.raw_text or "").strip()[:4000]
    subject = (payload.subject or "").strip()[:200]
    company_hint = (payload.company or "").strip()
    role_hint = (payload.role or "").strip()
    if not raw_text and not subject:
        raise HTTPException(status_code=400, detail="Tempel isi email atau pesan WhatsApp HRD terlebih dahulu.")
    _check_career_domain_or_raise(f"{subject}\n{raw_text}", allow_short_screening=False)

    parsed = parse_hr_message(raw_text, subject=subject, company_hint=company_hint, role_hint=role_hint)
    haystack = f"{subject} {raw_text} {company_hint}".lower()

    vkey = get_active_vault_key(user, request)
    profile = get_profile_data(user=user, vault_key=vkey) or db.profiles.get_candidate_profile(uid) or {}
    if payload.birth_date:
        profile = dict(profile)
        pi_copy = dict(profile.get("personal_info") or {})
        pi_copy.setdefault("birth_date", str(payload.birth_date).strip())
        profile["personal_info"] = pi_copy
    qa_list = db.qa.get_qa_list(user_id=uid)
    user_tier = normalize_tier(user.get("tier"))
    policy = get_tier_policy(user)
    effective_tier = user_tier if policy.get("can_gemini_ai") else "FREE"
    reply_info = build_hr_questionnaire_reply(
        raw_text, profile, parsed, qa_list, user_id=uid, tier=effective_tier, gemini_api_key=_resolve_gemini_key()
    )
    if reply_info["detected_questions"] >= 2 and parsed["status"] == "INTERVIEW" and not parsed["date"] and not parsed["meeting_link"]:
        parsed["status"] = "SCREENING"
        parsed["status_label"] = "Seleksi Administrasi / Screening"

    apps_resp = db.applications.get_applications(limit=500, user_id=uid)
    apps = apps_resp.get("jobs", []) if isinstance(apps_resp, dict) else []
    matched_job = None
    best_len = 0
    for a in apps:
        comp = str(a.get("company") or "").strip()
        if not comp:
            continue
        core_comp = re.sub(r"^(pt|cv|tbk|inc|ltd)\.?\s+", "", comp.lower()).strip()
        if len(core_comp) >= 3 and (comp.lower() in haystack or core_comp in haystack):
            if len(core_comp) > best_len:
                best_len = len(core_comp)
                matched_job = a

    note_parts = [f"[Sync HRD • {parsed['status_label']}]"]
    if parsed["date"]:
        note_parts.append(f"Jadwal: {parsed['date']}" + (f" {parsed['time']} WIB" if parsed["time"] else ""))
    if parsed["meeting_link"]:
        note_parts.append(f"Link: {parsed['meeting_link']}")
    sync_note = " | ".join(note_parts)

    action_taken = "updated"
    if matched_job:
        job_id = matched_job["job_id"]
        old_notes = str(matched_job.get("notes") or "").strip()
        new_notes = f"{old_notes}\n{sync_note}".strip() if old_notes else sync_note
        db.applications.update_application_status(
            job_id=job_id,
            status=parsed["status"],
            notes=new_notes,
            interview_date=parsed["date"] or None,
            user_id=uid,
        )
        result_job = {"job_id": job_id, "title": matched_job.get("title"), "company": matched_job.get("company"), "status": parsed["status"]}
    else:
        action_taken = "created"
        job_id = f"hrsync_{uuid.uuid4().hex[:10]}"
        title_val = parsed["role"] or (subject[:60] if subject else "Posisi dari Email HRD")
        comp_val = parsed["company"] or "Perusahaan (Sync HRD)"
        db.applications.record_application(
            job_id=job_id,
            platform="Email/WA HRD",
            title=title_val,
            company=comp_val,
            location="",
            url=parsed["meeting_link"] or "",
            status=parsed["status"],
            notes=sync_note,
            user_id=uid,
        )
        result_job = {"job_id": job_id, "title": title_val, "company": comp_val, "status": parsed["status"]}

    db.activity.log_activity(
        source="user",
        event_type="HR_EMAIL_SYNC",
        message=f"Sync HRD ({action_taken}): {result_job['company']} -> {parsed['status']}" + (f" ({parsed['date']})" if parsed["date"] else ""),
        user_id=uid,
    )
    return {
        "status": "ok",
        "action": action_taken,
        "parsed": parsed,
        "job": result_job,
        "detected_questions": reply_info["detected_questions"],
        "reply_text": reply_info["reply_text"],
        "ai_powered": reply_info.get("ai_powered", False),
        "ai_provider": reply_info.get("ai_provider", "Profil & Q&A Bank"),
    }


@router.get("/api/applications/{job_id}/followup")
def api_get_job_followup(job_id: str, request: Request):
    from core.ai_drafter import generate_followup_templates
    user = require_user(get_current_user(request))
    uid = user["id"]
    job = db.applications.get_application_by_job_id(job_id, uid)
    if not job:
        raise HTTPException(status_code=404, detail="Data lamaran tidak ditemukan.")
    prof = get_profile_data(user=user)
    templates = generate_followup_templates(job, prof)
    return {"status": "success", "data": templates}

@router.get("/api/seed")
@router.post("/api/seed")
def api_seed_database(request: Request, reset: bool = True):
    # OWASP A01: Destructive DB seed hanya boleh dijalankan oleh Admin
    admin_key = request.headers.get("X-Admin-Key", "").strip()
    user = get_current_user(request)
    key_ok = bool(settings.admin_api_key and admin_key and hmac.compare_digest(admin_key, settings.admin_api_key))
    is_admin = key_ok or (user and normalize_tier(user.get("tier")) == "ADMIN")
    if not is_admin:
        raise HTTPException(status_code=403, detail="Akses ditolak: Hanya Admin yang dapat menjalankan seed database.")
    from core.seed_db import seed_all
    res = seed_all(reset=reset)
    return res

@router.get("/api/applications/export/excel")
def api_export_applications_excel(request: Request):
    from core.recap_exporter import generate_excel_recap

    user = require_user(get_current_user(request))
    uid = user["id"]
    jobs = db.applications.get_all_applications(user_id=uid)
    candidate_name = user.get("full_name", "Kandidat")
    excel_path = generate_excel_recap(jobs, candidate_name=candidate_name)
    filename = os.path.basename(excel_path)
    return FileResponse(
        excel_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename
    )

@router.get("/api/applications/export/csv")
def api_export_applications_csv(request: Request):
    import csv as _csv
    user = require_user(get_current_user(request))
    uid = user["id"]
    candidate_name = (user.get("full_name", "Kandidat")).replace(" ", "_")
    jobs = db.applications.get_all_applications(user_id=uid)
    csv_path = os.path.join(OUTPUT_DIR, f"Rekap_Lamaran_{candidate_name}_{datetime.now().strftime('%Y%m%d')}.csv")
    fields = ["job_id", "platform", "title", "company", "location", "salary_range", "status", "applied_at", "url"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = _csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for j in jobs:
            writer.writerow(j)
    return FileResponse(
        csv_path,
        media_type="text/csv",
        filename=os.path.basename(csv_path)
    )
