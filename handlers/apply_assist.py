#!/usr/bin/env python3
"""
handlers/apply_assist.py
Apply-assist controller: fill a form from a job link, draft an application email, log an emailed application.
Flows live in application/usecases/forms/apply_assist.py.
"""
from fastapi import APIRouter, Depends, Request

from application.usecases.forms.apply_assist import (
    AutofillCommand,
    AutofillFromLink,
    DraftApplicationEmail,
    DraftCoverLetter,
    RecordEmailApplication,
)
from core.authz import require_user
from core.container import autofill_link_usecase, draft_cover_letter_usecase, draft_email_usecase, record_email_usecase
from core.deps import get_active_vault_key, get_current_user
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.forms import AutofillLinkRequest, CoverLetterRequest, DraftEmailRequest, RecordEmailSentRequest

router = APIRouter(tags=["apply-assist"])


@router.post("/api/links/autofill")
def api_autofill_job_link(payload: AutofillLinkRequest, request: Request, usecase: AutofillFromLink = Depends(autofill_link_usecase)):
    user = require_user(get_current_user(request))
    try:
        outcome = usecase.execute(AutofillCommand(
            user=user, vault_key=get_active_vault_key(user, request), url=payload.url, title=payload.title,
            company=payload.company, location=payload.location, record_to_crm=bool(payload.record_to_crm), status=payload.status,
        ))
    except DomainError as exc:
        raise http_error(exc)
    result, meta = outcome.result, outcome.result["meta"]
    return {
        "status": "success",
        "job_id": outcome.job_id,
        "message": f"Berhasil memetakan & mengisi {result['filled_count']} field untuk {meta['title']} di {meta['company']} ({meta['ats_name']})!",
        "meta": meta,
        "filled_count": result["filled_count"],
        "filled_fields": result["filled_fields"],
        "cover_letter": result["cover_letter"],
    }


@router.post("/api/email/draft-apply")
def api_draft_email_apply(payload: DraftEmailRequest, request: Request, usecase: DraftApplicationEmail = Depends(draft_email_usecase)):
    """Draft an HRD application email (Gmail compose) from a job post pasted from WhatsApp/Telegram/Instagram."""
    user = require_user(get_current_user(request))
    try:
        draft = usecase.execute(user, get_active_vault_key(user, request), payload.job_text, payload.to_email,
                                payload.title, payload.company, payload.language)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "draft": draft}


@router.post("/api/cover-letter/draft")
def api_draft_cover_letter(payload: CoverLetterRequest, request: Request, usecase: DraftCoverLetter = Depends(draft_cover_letter_usecase)):
    """Cover letter for one job post (pasted description). Gemini writes the body on plans that include it."""
    user = require_user(get_current_user(request))
    try:
        result = usecase.execute(user, get_active_vault_key(user, request), payload.job_text, payload.title,
                                 payload.company, payload.language)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", **result}


@router.post("/api/email/record-sent")
def api_record_email_apply_sent(payload: RecordEmailSentRequest, request: Request, usecase: RecordEmailApplication = Depends(record_email_usecase)):
    """Log an emailed application to the Kanban CRM once the user has sent it."""
    user = require_user(get_current_user(request))
    result = usecase.execute(user["id"], payload.to_email, payload.title, payload.company, payload.subject, payload.location)
    return {"status": "success", "job_id": result["job_id"], "message": f"Lamaran email ke {result['company']} berhasil dicatat ke Kanban CRM!"}
