#!/usr/bin/env python3
"""
routers/forms_ai.py
Excel biodata autofill, ATS link autofill, CV Tailor & PDF export,
Multi-CV variants, AI Interview STAR prep, and Job Match/Discovery APIs.
"""

import os
import shutil
import time
from datetime import datetime
from typing import List

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from core.authz import get_tier_policy, normalize_tier, require_feature, require_user
from core.database import BASE_DIR, db
from core.deps import (
    MAX_EXCEL_UPLOAD_BYTES,
    OUTPUT_DIR,
    UPLOAD_DIR,
    _maybe_reload,
    get_active_vault_key,
    get_config_data,
    get_current_user,
    get_profile_data,
    save_profile_data,
)
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from services.biodata_template import ensure_sample_biodata_template
from services.job_discovery import build_fallback_job_cards, fetch_live_jobstreet_jobs, score_and_rank_jobs
from services.url_safety import UnsafeUrlError, validate_public_http_url

from schemas.forms import AutofillLinkRequest, CvExportRequest, CvTailorRequest, DraftEmailRequest, InterviewEvaluateRequest, InterviewGenerateRequest, MatchScoreRequest, QuickTailorRequest, RecordEmailSentRequest
router = APIRouter(tags=["forms-ai"])




@router.post("/api/forms/fill-excel")
async def api_fill_excel(request: Request, file: UploadFile = File(...)):
    user = require_user(get_current_user(request))
    require_feature(user, "can_excel_fill", "Isi Biodata Excel HRD")
    fname_lower = (file.filename or "").lower()
    if not fname_lower.endswith((".xlsx", ".xlsm", ".xls")):
        raise HTTPException(status_code=400, detail="Hanya berkas formulir Excel (.xls / .xlsx / .xlsm) yang didukung.")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # OWASP A01: Path Sanitization on uploaded filename
    safe_raw = os.path.basename(file.filename or "form.xlsx").replace(" ", "_")
    safe_filename = "".join(c for c in safe_raw if c.isalnum() or c in "._-")
    input_path = os.path.join(UPLOAD_DIR, f"{timestamp}_{safe_filename}")
    base_stem, ext_part = os.path.splitext(safe_filename)
    out_ext = ".xlsm" if ext_part.lower() == ".xlsm" else ".xlsx"
    output_filename = f"Terisi_{timestamp}_{base_stem}{out_ext}"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    if os.path.getsize(input_path) > MAX_EXCEL_UPLOAD_BYTES:
        try:
            os.remove(input_path)
        except Exception:
            pass
        raise HTTPException(status_code=413, detail="Ukuran berkas Excel melebihi batas maksimal 5 MB.")

    with open(input_path, "rb") as _mf:
        head_magic = _mf.read(8)
    if head_magic == bytes.fromhex("d0cf11e0a1b11ae1"):
        out_ext = ".xls"
    output_filename = f"Terisi_{timestamp}_{base_stem}{out_ext}"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    try:
        import core.excel_filler
        _maybe_reload(core.excel_filler)
        from core.excel_filler import fill_hr_biodata_excel
        uid = user["id"]
        vkey = get_active_vault_key(user, request)
        profile = get_profile_data(user=user, vault_key=vkey)
        if profile.get("vault_security", {}).get("locked"):
            raise HTTPException(status_code=423, detail="VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN untuk men-decode data sebelum mengisi formulir Excel.")

        matched_count, matched_details = fill_hr_biodata_excel(input_path, output_path, profile)

        # Simpan riwayat form di database
        db.generated_forms.record_generated_form(
            original_filename=file.filename,
            output_filename=output_filename,
            file_path=output_path,
            matched_count=matched_count,
            matched_details=matched_details,
            user_id=uid
        )
        db.activity.log_activity(source="excel", event_type="EXCEL_FILL", message=f"Formulir Excel '{file.filename}' berhasil diisi otomatis ({matched_count} kolom terisi).", user_id=uid)

        return {
            "status": "success",
            "message": f"Berhasil mengisi {matched_count} kolom otomatis pada formulir biodata Excel!",
            "download_url": f"/api/forms/download/{output_filename}",
            "filename": output_filename,
            "matched_count": matched_count,
            "matched_cells": matched_details
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Gagal memproses file Excel: {str(e)}")
    finally:
        try:
            if os.path.exists(input_path):
                os.remove(input_path)
        except Exception:
            pass

@router.get("/api/forms/history")
def api_get_forms_history(request: Request, limit: int = 25):
    user = require_user(get_current_user(request))
    raw_forms = db.generated_forms.get_generated_forms(limit=limit * 2, user_id=user["id"])
    forms = [f for f in raw_forms if f.get("file_path") and os.path.exists(f["file_path"])][:limit]
    return {"status": "success", "total": len(forms), "forms": forms}

@router.post("/api/forms/fill-sample")
def api_fill_sample(request: Request):
    user = require_user(get_current_user(request))
    require_feature(user, "can_excel_fill", "Isi Biodata Excel HRD")
    sample_path = ensure_sample_biodata_template(BASE_DIR)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"Terisi_{timestamp}_Contoh_Biodata_Karivio.xlsx"
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    try:
        from core.excel_filler import fill_hr_biodata_excel
        uid = user["id"]
        vkey = get_active_vault_key(user, request)
        profile = get_profile_data(user=user, vault_key=vkey)
        if profile.get("vault_security", {}).get("locked"):
            raise HTTPException(status_code=423, detail="VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN untuk men-decode data sebelum mengisi formulir Excel.")

        matched_count, matched_details = fill_hr_biodata_excel(sample_path, output_path, profile)

        db.generated_forms.record_generated_form(
            original_filename="Formulir_Biodata_Pelamar_Karivio.xlsx",
            output_filename=output_filename,
            file_path=output_path,
            matched_count=matched_count,
            matched_details=matched_details,
            user_id=uid
        )
        db.activity.log_activity(source="excel", event_type="EXCEL_FILL", message=f"Formulir sampel 'Formulir_Biodata_Pelamar_Karivio.xlsx' berhasil diisi otomatis ({matched_count} kolom).", user_id=uid)

        return {
            "status": "success",
            "message": f"Berhasil mengisi {matched_count} kolom otomatis pada template biodata contoh!",
            "download_url": f"/api/forms/download/{output_filename}",
            "filename": output_filename,
            "matched_count": matched_count,
            "matched_cells": matched_details
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Gagal memproses template contoh: {str(e)}")

@router.get("/api/forms/download/{filename}")
def api_download_form(filename: str, request: Request):
    user = require_user(get_current_user(request))
    # OWASP A01: Prevent Path Traversal attacks
    safe_name = os.path.basename(filename)
    if not safe_name or safe_name != filename or ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Nama berkas tidak valid.")

    # OWASP API1 (BOLA / Anti-IDOR): Pastikan berkas hanya bisa diunduh pemiliknya atau Admin
    owner_uid = db.generated_forms.get_form_owner(safe_name)
    is_admin = normalize_tier(user.get("tier")) == "ADMIN"
    if not is_admin and (not owner_uid or owner_uid != user["id"]):
        raise HTTPException(status_code=403, detail="Akses ditolak: Anda tidak memiliki izin untuk mengunduh berkas ini.")

    path = os.path.abspath(os.path.join(OUTPUT_DIR, safe_name))
    if not path.startswith(os.path.abspath(OUTPUT_DIR)):
        raise HTTPException(status_code=403, detail="Akses direktori ditolak.")

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")
    if safe_name.lower().endswith(".pdf"):
        return FileResponse(path, filename=safe_name, media_type="application/pdf")
    is_biff8 = open(path, "rb").read(8) == bytes.fromhex("d0cf11e0a1b11ae1")
    dl_name = (safe_name[:-5] + ".xls") if (is_biff8 and safe_name.lower().endswith(".xlsx")) else safe_name
    mtype = "application/vnd.ms-excel" if (is_biff8 or dl_name.lower().endswith(".xls")) else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    return FileResponse(path, filename=dl_name, media_type=mtype)


@router.post("/api/cv/tailor")
def api_cv_tailor(payload: CvTailorRequest, request: Request):
    """Menganalisis Job Description vs Profil Kandidat dan menghasilkan CV ATS yang disesuaikan."""
    import core.cv_tailor
    _maybe_reload(core.cv_tailor)
    from core.cv_tailor import analyze_and_tailor_cv, render_ats_cv_html

    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    job_title = (payload.job_title or "").strip()
    company = (payload.company or "").strip()
    job_description = (payload.job_description or "").strip()
    template = (payload.template or "resume_com").strip().lower()
    extra_keywords = payload.extra_keywords or []

    cfg = get_config_data()
    gemini_key = (cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")) if policy.get("can_gemini_ai") else ""

    result = analyze_and_tailor_cv(
        profile=profile,
        job_title=job_title,
        company=company,
        job_description=job_description,
        extra_keywords=extra_keywords,
        api_key=gemini_key,
    )
    preview_html = render_ats_cv_html(profile=profile, tailored=result["tailored"], template=template)
    return {
        "status": "ok",
        **result,
        "template": template,
        "preview_html": preview_html,
    }


@router.post("/api/cv/export-pdf")
def api_cv_export_pdf(payload: CvExportRequest, request: Request):
    """Merender CV ATS ke berkas PDF A4 asli (teks dapat diseleksi & 100% ATS-friendly)."""
    import core.cv_tailor
    _maybe_reload(core.cv_tailor)
    from core.cv_tailor import analyze_and_tailor_cv, render_ats_cv_html

    user = require_user(get_current_user(request))
    require_feature(user, "can_export_pdf", "Ekspor PDF CV ATS")
    uid = user["id"]
    check_endpoint_rate_limit(
        "pdf_export",
        uid,
        limit=10,
        window_sec=300,
        message="Batas ekspor PDF sementara tercapai (maks 10x per 5 menit). Mohon tunggu sebentar.",
    )
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    template = (payload.template or "resume_com").strip().lower()
    tailored = payload.tailored
    if not tailored:
        res = analyze_and_tailor_cv(
            profile=profile,
            job_title=(payload.job_title or "").strip(),
            company=(payload.company or "").strip(),
            job_description=(payload.job_description or "").strip(),
            extra_keywords=payload.extra_keywords or [],
        )
        tailored = res["tailored"]

    cv_html = render_ats_cv_html(profile=profile, tailored=tailored, template=template)
    full_name = (profile.get("personal_info", {}) or {}).get("full_name") or profile.get("full_name") or (user.get("full_name") if user else "") or "Kandidat"
    safe_person = "".join(c if c.isalnum() else "_" for c in full_name).strip("_") or "Kandidat"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_filename = f"CV_ATS_{safe_person}_{ts}.pdf"
    pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(cv_html, wait_until="load")
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                margin={"top": "12mm", "bottom": "12mm", "left": "14mm", "right": "14mm"},
            )
            browser.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal merender PDF ATS: {str(e)}")

    # Catat kepemilikan PDF di DB agar terlindungi Anti-IDOR pada /api/forms/download
    try:
        db.generated_forms.record_generated_form(
            original_filename=f"CV_ATS_{template}.pdf",
            output_filename=pdf_filename,
            file_path=pdf_path,
            matched_count=0,
            matched_details=[],
            user_id=uid,
        )
    except Exception as e:
        print(f"[CV PDF ownership log warning] {e}")

    return {
        "status": "ok",
        "filename": pdf_filename,
        "download_url": f"/api/forms/download/{pdf_filename}",
    }


@router.post("/api/cv/quick-tailor-pdf")
def api_cv_quick_tailor_pdf(payload: QuickTailorRequest, request: Request):
    """1-Klik Tailor CV + Render PDF ATS langsung dari Floating Widget Ekstensi Chrome/Firefox."""
    import base64 as _b64
    import core.cv_tailor
    _maybe_reload(core.cv_tailor)
    from core.cv_tailor import analyze_and_tailor_cv

    user = require_user(get_current_user(request))
    require_feature(user, "can_export_pdf", "1-Klik Tailor CV PDF")
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    job_title = (payload.job_title or "").strip()
    company = (payload.company or "").strip()
    job_description = (payload.job_description or "").strip()

    analyzed = analyze_and_tailor_cv(
        profile=profile,
        job_title=job_title,
        company=company,
        job_description=job_description,
    )
    export_res = api_cv_export_pdf(
        CvExportRequest(
            template=(payload.template or "executive").strip().lower(),
            tailored=analyzed["tailored"],
            job_title=job_title,
            company=company,
            job_description=job_description,
        ),
        request,
    )
    pdf_path = os.path.join(OUTPUT_DIR, export_res["filename"])
    pdf_b64 = ""
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as fh:
            pdf_b64 = _b64.b64encode(fh.read()).decode("ascii")

    return {
        "status": "ok",
        "filename": export_res["filename"],
        "download_url": export_res["download_url"],
        "match_score": analyzed.get("match_score", 0),
        "matched_keywords": analyzed.get("matched_keywords", [])[:8],
        "base64": pdf_b64,
    }


@router.get("/api/cv/latest-pdf")
def api_cv_latest_pdf(request: Request):
    """Mengembalikan berkas CV ATS PDF terbaru milik user (atau merender baru otomatis) untuk Auto-Upload Ekstensi Chrome."""
    user = require_user(get_current_user(request))
    uid = user["id"]
    forms = db.generated_forms.get_generated_forms(limit=30, user_id=uid)
    for f in forms:
        fn = f.get("output_filename") or ""
        fp = f.get("file_path") or ""
        if fn.lower().endswith(".pdf") and fp and os.path.exists(fp):
            return FileResponse(fp, filename=fn, media_type="application/pdf")

    # Belum ada PDF tersimpan -> render otomatis 1 CV ATS terbaru
    res = api_cv_export_pdf(CvExportRequest(template="executive"), request)
    pdf_path = os.path.join(OUTPUT_DIR, res["filename"])
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=500, detail="Gagal menyiapkan berkas CV PDF.")
    return FileResponse(pdf_path, filename=res["filename"], media_type="application/pdf")


@router.post("/api/interview/generate")
def api_interview_generate(payload: InterviewGenerateRequest, request: Request):
    """Menghasilkan 8 pertanyaan interview spesifik lowongan beserta panduan jawaban Metode STAR."""
    import core.interview_prep
    _maybe_reload(core.interview_prep)
    from core.interview_prep import generate_interview_prep

    user = require_user(get_current_user(request))
    policy = require_feature(user, "can_interview_ai", "Latihan Interview AI (STAR)")
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    role = (payload.role or payload.job_title or "").strip()
    company = (payload.company or "").strip()
    job_description = (payload.job_description or "").strip()
    interview_stage = (payload.interview_stage or "HR & User").strip()

    cfg = get_config_data()
    gemini_key = (cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")) if policy.get("can_gemini_ai") else ""

    data = generate_interview_prep(
        profile=profile,
        role=role,
        company=company,
        job_description=job_description,
        interview_stage=interview_stage,
        api_key=gemini_key,
    )
    return {"status": "ok", **data}


@router.post("/api/interview/evaluate")
def api_interview_evaluate(payload: InterviewEvaluateRequest, request: Request):
    """Mengevaluasi jawaban latihan interview kandidat berdasarkan struktur STAR & memberikan saran perbaikan."""
    import core.interview_prep
    _maybe_reload(core.interview_prep)
    from core.interview_prep import evaluate_interview_answer

    user = require_user(get_current_user(request))
    policy = require_feature(user, "can_interview_ai", "Evaluasi Jawaban Interview AI")
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    question = (payload.question or "").strip()
    user_answer = (payload.user_answer or "").strip()
    role = (payload.role or "").strip()
    company = (payload.company or "").strip()

    if not user_answer:
        raise HTTPException(status_code=400, detail="Jawaban latihan belum diisi.")

    cfg = get_config_data()
    gemini_key = (cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")) if policy.get("can_gemini_ai") else ""

    result = evaluate_interview_answer(
        question=question,
        user_answer=user_answer,
        role=role,
        company=company,
        profile=profile,
        api_key=gemini_key,
    )
    return {"status": "ok", **result}


@router.post("/api/jobs/match-score")
def api_jobs_match_score(payload: MatchScoreRequest, request: Request):
    """Menghitung Live Match Score & Keyword Gap untuk Ekstensi Chrome (JobStreet/LinkedIn/Glints/ATS)."""
    import core.cv_tailor
    _maybe_reload(core.cv_tailor)
    from core.cv_tailor import extract_jd_keywords, _profile_corpus, _display_kw

    user = require_user(get_current_user(request))
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)

    job_title = (payload.job_title or payload.title or "").strip()
    company = (payload.company or "").strip()
    job_description = (payload.job_description or payload.description or "").strip()

    jd_keywords = extract_jd_keywords(job_description, job_title)
    corpus = _profile_corpus(profile)
    matched: List[str] = []
    missing: List[str] = []
    for kw in jd_keywords:
        if kw.lower() in corpus:
            matched.append(_display_kw(kw))
        else:
            missing.append(_display_kw(kw))

    if jd_keywords:
        ratio = len(matched) / len(jd_keywords)
        score = max(35, min(98, int(round(42 + ratio * 56))))
    else:
        # Fallback title token match
        title_tokens = [w for w in job_title.lower().split() if len(w) >= 3]
        hits = sum(1 for w in title_tokens if w in corpus)
        score = max(48, min(92, int(round(55 + (hits / max(1, len(title_tokens))) * 35))))

    label = (
        "Sangat Cocok" if score >= 80
        else "Cocok" if score >= 68
        else "Cukup Cocok" if score >= 55
        else "Perlu Penyesuaian"
    )
    return {
        "status": "ok",
        "score": score,
        "label": label,
        "job_title": job_title,
        "company": company,
        "matched": matched[:10],
        "missing": missing[:8],
        "total_keywords": len(jd_keywords),
    }


@router.get("/api/jobs/discover")
def api_jobs_discover(request: Request, keyword: str = "", location: str = "", limit: int = 12, min_salary: int = 0, strict_area: bool = True):
    """Mencari lowongan aktif langsung (khusus Mobile & Web Quick-Apply tanpa Ekstensi Chrome) + Match Score + Filter Gaji & Area."""
    import re as _re
    import core.cv_tailor
    _maybe_reload(core.cv_tailor)
    from core.cv_tailor import _profile_corpus, _get_personal

    user = require_user(get_current_user(request))
    uid = user["id"]
    vkey = get_active_vault_key(user, request)
    profile = get_profile_data(user=user, vault_key=vkey)
    p = _get_personal(profile)

    kw = (keyword or "").strip()
    if not kw:
        kw = (p.get("headline") or "Finance Accounting").split("|")[0].split("-")[0].strip() or "Finance Accounting"
    loc = (location or p.get("city") or "Jakarta").strip()
    lim = max(4, min(20, int(limit or 12)))
    if not min_salary:
        raw_sal = _re.sub(r"[^0-9]", "", str(profile.get("expected_salary") or p.get("expected_salary") or ""))
        min_salary = int(raw_sal) if raw_sal else 0

    raw_apps = db.applications.get_applications(limit=500, user_id=uid)
    existing_apps = raw_apps.get("jobs", raw_apps.get("applications", [])) if isinstance(raw_apps, dict) else (raw_apps if isinstance(raw_apps, list) else [])
    applied_ids = {str(a.get("job_id") or "").replace("js_", "") for a in existing_apps if isinstance(a, dict)}
    applied_pairs = {((a.get("title") or "").lower(), (a.get("company") or "").lower()) for a in existing_apps if isinstance(a, dict)}
    blacklist_kws = [b.strip().lower() for b in (profile.get("blacklist_keywords") or []) if b.strip()]

    live_jobs = fetch_live_jobstreet_jobs(kw, loc, blacklist_kws, applied_pairs, applied_ids, limit=lim, min_salary=min_salary, strict_area=strict_area)

    scored_jobs = score_and_rank_jobs(live_jobs, _profile_corpus(profile))
    if not scored_jobs:
        scored_jobs = build_fallback_job_cards(kw, loc, min_salary)
    full_name = p.get("full_name") or (user.get("full_name") if user else "Kandidat")
    exp_sal = str(profile.get("expected_salary") or p.get("expected_salary") or "Sesuai standar perusahaan").strip()
    summary = (profile.get("summary") or p.get("about") or f"Profesional berpengalaman di bidang {kw}.").strip()
    quick_copy = {
        "full_name": full_name,
        "email": p.get("email") or "",
        "phone": p.get("phone") or "",
        "city": p.get("city") or loc,
        "expected_salary": exp_sal,
        "headline": p.get("headline") or kw,
        "summary": summary,
    }
    return {
        "status": "ok",
        "keyword": kw,
        "location": loc,
        "jobs": scored_jobs,
        "quick_copy": quick_copy,
    }


@router.get("/api/cv/variants")
def api_list_cv_variants(request: Request):
    """Daftar profil Multi-CV / Multi-Role milik user aktif."""
    import core.multi_cv
    _maybe_reload(core.multi_cv)
    from core.multi_cv import list_cv_variants

    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)
    return {"status": "ok", "max_variants": policy["max_cv_variants"], **list_cv_variants(uid, profile)}


@router.post("/api/cv/variants")
def api_upsert_cv_variant(payload: dict, request: Request):
    """Membuat atau memperbarui versi CV/Role baru (batas sesuai paket langganan)."""
    import core.multi_cv
    _maybe_reload(core.multi_cv)
    from core.multi_cv import upsert_cv_variant

    user = require_user(get_current_user(request))
    policy = get_tier_policy(user)
    uid = user["id"]
    profile = db.profiles.get_candidate_profile(uid) or get_profile_data(user=user)
    try:
        res = upsert_cv_variant(uid, payload, profile, max_variants=int(policy["max_cv_variants"]))
        return {"status": "ok", "max_variants": policy["max_cv_variants"], **res}
    except ValueError as e:
        raise HTTPException(status_code=402 if policy["tier"] in ("UNPAID", "STANDAR") else 400, detail=str(e))


@router.post("/api/cv/variants/{variant_id}/activate")
def api_activate_cv_variant(variant_id: str, request: Request):
    """Mengaktifkan versi CV/Role tertentu dan menyinkronkannya ke profil Autopilot aktif."""
    import core.multi_cv
    _maybe_reload(core.multi_cv)
    from core.multi_cv import activate_cv_variant

    user = require_user(get_current_user(request))
    uid = user["id"]
    active = activate_cv_variant(uid, variant_id)
    if not active:
        raise HTTPException(status_code=404, detail="Profil CV tidak ditemukan.")

    # Sinkronkan headline, summary, dan skills ke profil kandidat aktif agar Autopilot & Ekstensi ikut berubah
    try:
        prof = get_profile_data(user=user)
        p_info = prof.get("personal_info") if isinstance(prof.get("personal_info"), dict) else {}
        if active.get("headline"):
            p_info["headline"] = active["headline"]
            prof["headline"] = active["headline"]
        if active.get("summary"):
            p_info["about"] = active["summary"]
            prof["summary"] = active["summary"]
        if active.get("skills"):
            prof["skills"] = active["skills"]
        if active.get("expected_salary"):
            p_info["expected_salary"] = active["expected_salary"]
            prof["expected_salary"] = active["expected_salary"]
        prof["personal_info"] = p_info
        save_profile_data(prof, user=user)
    except Exception as e:
        print(f"[MultiCV sync warning] {e}")

    return {"status": "ok", "active_variant": active}


@router.delete("/api/cv/variants/{variant_id}")
def api_delete_cv_variant(variant_id: str, request: Request):
    """Menghapus versi CV/Role yang tidak lagi digunakan."""
    import core.multi_cv
    _maybe_reload(core.multi_cv)
    from core.multi_cv import delete_cv_variant

    user = require_user(get_current_user(request))
    uid = user["id"]
    try:
        res = delete_cv_variant(uid, variant_id)
        return {"status": "ok", **res}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


def _validate_public_http_url(raw_url: str) -> str:
    try:
        return validate_public_http_url(raw_url)
    except UnsafeUrlError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post("/api/links/autofill")
def api_autofill_job_link(payload: AutofillLinkRequest, request: Request):
    from core.link_autofill import autofill_from_job_link

    user = require_user(get_current_user(request))
    require_feature(user, "can_link_autofill", "Isi Lamaran via Link ATS")
    uid = user["id"]

    url = (payload.url or "").strip()
    if not url:
        raise HTTPException(status_code=400, detail="Tautan (URL) lowongan wajib diisi.")
    url = _validate_public_http_url(url)

    custom_title = (payload.title or "").strip()
    custom_company = (payload.company or "").strip()
    custom_location = (payload.location or "").strip()
    record_to_crm = bool(payload.record_to_crm)
    initial_status = (payload.status or "APPLIED").strip().upper()

    vkey = get_active_vault_key(user, request)
    profile = get_profile_data(user=user, vault_key=vkey)
    if profile.get("vault_security", {}).get("locked"):
        raise HTTPException(
            status_code=423,
            detail="VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci. Masukkan Kode Keamanan / PIN untuk men-decode data sebelum mengisi formulir Link ATS."
        )
    cfg = get_config_data()
    gemini_key = cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")

    try:
        result = autofill_from_job_link(
            url=url,
            profile=profile,
            custom_title=custom_title,
            custom_company=custom_company,
            custom_location=custom_location,
            api_key=gemini_key,
            user_id=uid
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    meta = result["meta"]
    job_id = f"link-{int(time.time() * 1000)}"

    if record_to_crm:
        db.applications.record_application(
            job_id=job_id,
            platform=meta["platform"],
            title=meta["title"],
            company=meta["company"],
            location=meta["location"],
            url=meta["url"],
            status=initial_status,
            notes=f"Diisi otomatis via Isi Lamaran via Link ({meta['ats_name']}) • {result['filled_count']} field terisi",
            salary_range=meta.get("salary_range", "Rp 9.500.000 - Rp 12.500.000"),
            user_id=uid
        )
        db.activity.log_activity(
            source="link_autofill",
            event_type="LINK_AUTOFILL",
            message=f"Formulir tautan {meta['ats_name']} ({meta['title']} - {meta['company']}) berhasil diisi ({result['filled_count']} field) & dicatat ke Tracker ({initial_status}).",
            user_id=uid
        )

    return {
        "status": "success",
        "job_id": job_id,
        "message": f"Berhasil memetakan & mengisi {result['filled_count']} field untuk {meta['title']} di {meta['company']} ({meta['ats_name']})!",
        "meta": meta,
        "filled_count": result["filled_count"],
        "filled_fields": result["filled_fields"],
        "cover_letter": result["cover_letter"]
    }


@router.post("/api/email/draft-apply")
def api_draft_email_apply(payload: DraftEmailRequest, request: Request):
    """Susun draft email lamaran HRD (Gmail Compose) dari teks loker WA/Telegram/IG."""
    from core.email_apply import draft_email_application

    user = require_user(get_current_user(request))
    require_feature(user, "can_link_autofill", "AI Email Apply (Gmail)")
    uid = user["id"]
    policy = get_tier_policy(user)

    vkey = get_active_vault_key(user, request)
    profile = get_profile_data(user=user, vault_key=vkey)
    if profile.get("vault_security", {}).get("locked"):
        raise HTTPException(
            status_code=423,
            detail="VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci. Masukkan PIN Pengaman terlebih dahulu sebelum menyusun draft email lamaran.",
        )

    cfg = get_config_data()
    gemini_key = cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")

    try:
        draft = draft_email_application(
            job_text=payload.job_text or "",
            profile=profile,
            custom_to_email=payload.to_email or "",
            custom_title=payload.title or "",
            custom_company=payload.company or "",
            language=payload.language or "auto",
            api_key=gemini_key,
            user_id=uid,
            use_gemini=bool(policy.get("can_gemini_ai", False)),
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))

    return {"status": "success", "draft": draft}


@router.post("/api/email/record-sent")
def api_record_email_apply_sent(payload: RecordEmailSentRequest, request: Request):
    """Catat lamaran email HRD (Gmail) ke Kanban CRM setelah user klik Kirim."""
    user = require_user(get_current_user(request))
    uid = user["id"]

    to_email = (payload.to_email or "").strip()
    title = (payload.title or "Staff / Specialist").strip()
    company = (payload.company or "Perusahaan Tujuan").strip()
    subject = (payload.subject or "").strip()
    location = (payload.location or "Indonesia").strip()

    job_id = f"email-{int(time.time() * 1000)}"
    db.applications.record_application(
        job_id=job_id,
        platform="Email HRD",
        title=title,
        company=company,
        location=location,
        url=f"mailto:{to_email}" if to_email else "",
        status="APPLIED",
        notes=f"AI Email Apply (Gmail) ke {to_email or 'HRD'} • Subjek: {subject[:80]}",
        salary_range="-",
        user_id=uid,
    )
    db.activity.log_activity(
        source="email_apply",
        event_type="EMAIL_APPLY",
        message=f"Lamaran Email HRD ({title} - {company}) ke {to_email or 'HRD'} dicatat ke Kanban CRM.",
        user_id=uid,
    )
    return {"status": "success", "job_id": job_id, "message": f"Lamaran email ke {company} berhasil dicatat ke Kanban CRM!"}
