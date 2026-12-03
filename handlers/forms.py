#!/usr/bin/env python3
"""
handlers/forms.py
Excel biodata autofill controller: fill an uploaded or sample HR form, history, protected download.
Rules live in domain/forms.py; flows in application/usecases/forms/files.py.
"""
from fastapi import APIRouter, Depends, File, Request, UploadFile, Query
from fastapi.responses import FileResponse

from application.usecases.forms.files import DownloadForm, FillExcelForm, FillSampleForm, ListForms
from core.authz import require_user
from core.container import download_form_usecase, fill_excel_usecase, fill_sample_usecase, list_forms_usecase
from core.deps import get_active_vault_key, get_current_user
from domain.exceptions import DomainError
from handlers.error_mapping import http_error

router = APIRouter(tags=["forms"])


def _fill_response(filled, message: str) -> dict:
    return {
        "status": "success",
        "message": message,
        "download_url": f"/api/forms/download/{filled.filename}",
        "filename": filled.filename,
        "matched_count": filled.matched_count,
        "matched_cells": filled.matched_details,
    }


@router.post("/api/forms/fill-excel")
def api_fill_excel(request: Request, file: UploadFile = File(...), usecase: FillExcelForm = Depends(fill_excel_usecase)):
    user = require_user(get_current_user(request))
    try:
        filled = usecase.execute(user, file.filename or "", file.file, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return _fill_response(filled, f"Berhasil mengisi {filled.matched_count} kolom otomatis pada formulir biodata Excel!")


@router.get("/api/forms/history")
def api_get_forms_history(request: Request, limit: int = Query(25, ge=1, le=100), usecase: ListForms = Depends(list_forms_usecase)):
    user = require_user(get_current_user(request))
    forms = usecase.execute(user["id"], limit)
    return {"status": "success", "total": len(forms), "forms": forms}


@router.post("/api/forms/fill-sample")
def api_fill_sample(request: Request, usecase: FillSampleForm = Depends(fill_sample_usecase)):
    user = require_user(get_current_user(request))
    try:
        filled = usecase.execute(user, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return _fill_response(filled, f"Berhasil mengisi {filled.matched_count} kolom otomatis pada template biodata contoh!")


@router.get("/api/forms/download/{filename}")
def api_download_form(filename: str, request: Request, usecase: DownloadForm = Depends(download_form_usecase)):
    user = require_user(get_current_user(request))
    try:
        target = usecase.execute(user, filename)
    except DomainError as exc:
        raise http_error(exc)
    return FileResponse(target.path, filename=target.filename, media_type=target.media_type)
