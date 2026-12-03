#!/usr/bin/env python3
"""
handlers/cv.py
CV controller: ATS tailoring, PDF export, one-click tailor, latest PDF, and multi-CV variants.
Flows live in application/usecases/forms/cv.py.
"""
from typing import Any, Dict

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse

from application.usecases.forms.cv import (
    ActivateCvVariant,
    DeleteCvVariant,
    ExportCvPdf,
    LatestCvPdf,
    ListCvVariants,
    QuickTailorPdf,
    TailorCv,
    UpsertCvVariant,
)
from core.authz import require_user
from core.container import (
    activate_cv_variant_usecase,
    delete_cv_variant_usecase,
    export_cv_pdf_usecase,
    latest_cv_pdf_usecase,
    list_cv_variants_usecase,
    quick_tailor_usecase,
    tailor_cv_usecase,
    upsert_cv_variant_usecase,
)
from core.deps import get_active_vault_key, get_current_user
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.forms import CvExportRequest, CvTailorRequest, QuickTailorRequest

router = APIRouter(tags=["cv"])


@router.post("/api/cv/tailor")
def api_cv_tailor(payload: CvTailorRequest, request: Request, usecase: TailorCv = Depends(tailor_cv_usecase)):
    """Analyse a job description against the profile and return an ATS CV tailored to it."""
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, payload.job_title, payload.company, payload.job_description, payload.template,
                               payload.extra_keywords, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)


@router.post("/api/cv/export-pdf")
def api_cv_export_pdf(payload: CvExportRequest, request: Request, usecase: ExportCvPdf = Depends(export_cv_pdf_usecase)):
    """Render the ATS CV to a real A4 PDF (selectable text, ATS friendly)."""
    user = require_user(get_current_user(request))
    try:
        pdf = usecase.execute(user, payload.template, payload.tailored, payload.job_title, payload.company,
                              payload.job_description, payload.extra_keywords, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "ok", "filename": pdf.filename, "download_url": f"/api/forms/download/{pdf.filename}"}


@router.post("/api/cv/quick-tailor-pdf")
def api_cv_quick_tailor_pdf(payload: QuickTailorRequest, request: Request, usecase: QuickTailorPdf = Depends(quick_tailor_usecase)):
    """One-click tailor + PDF straight from the browser extension widget."""
    user = require_user(get_current_user(request))
    try:
        result = usecase.execute(user, payload.job_title, payload.company, payload.job_description, payload.template,
                                 get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return {
        "status": "ok",
        "filename": result.filename,
        "download_url": f"/api/forms/download/{result.filename}",
        "match_score": result.match_score,
        "matched_keywords": result.matched_keywords,
        "base64": result.base64,
    }


@router.get("/api/cv/latest-pdf")
def api_cv_latest_pdf(request: Request, usecase: LatestCvPdf = Depends(latest_cv_pdf_usecase)):
    """The newest saved CV PDF (rendered on demand when none exists) for extension auto-upload."""
    user = require_user(get_current_user(request))
    try:
        pdf = usecase.execute(user, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return FileResponse(pdf.path, filename=pdf.filename, media_type="application/pdf")


@router.get("/api/cv/variants")
def api_list_cv_variants(request: Request, usecase: ListCvVariants = Depends(list_cv_variants_usecase)):
    user = require_user(get_current_user(request))
    return usecase.execute(user)


@router.post("/api/cv/variants")
def api_upsert_cv_variant(payload: Dict[str, Any], request: Request, usecase: UpsertCvVariant = Depends(upsert_cv_variant_usecase)):
    # The body is a free-form variant document, so it stays a plain dict.
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, payload)
    except DomainError as exc:
        raise http_error(exc)


@router.post("/api/cv/variants/{variant_id}/activate")
def api_activate_cv_variant(variant_id: str, request: Request, usecase: ActivateCvVariant = Depends(activate_cv_variant_usecase)):
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, variant_id)
    except DomainError as exc:
        raise http_error(exc)


@router.delete("/api/cv/variants/{variant_id}")
def api_delete_cv_variant(variant_id: str, request: Request, usecase: DeleteCvVariant = Depends(delete_cv_variant_usecase)):
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, variant_id)
    except DomainError as exc:
        raise http_error(exc)
