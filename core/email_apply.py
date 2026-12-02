#!/usr/bin/env python3
"""
core/email_apply.py
AI Email Apply (Gmail) — ekstrak email HRD, format subjek, dan susun cover email
profesional dari teks loker WA / Telegram / Instagram, lalu buka langsung di Gmail Compose
(Mode Copilot Aman: tanpa OAuth Gmail API, tanpa simpan kata sandi email).
"""

import json
import re
from typing import Any, Dict, List, Optional
from urllib.parse import quote

from core.ai_drafter import call_gemini_api

_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_SUBJECT_HINT_RE = re.compile(
    r"(?:subje[ck]t|format\s+subje[ck]t)\s*[:=\-]\s*([^\n]{3,120})",
    re.IGNORECASE,
)


def extract_emails_from_text(text: str) -> List[str]:
    found = _EMAIL_RE.findall(text or "")
    seen = []
    for em in found:
        low = em.strip().lower().rstrip(".,;:")
        if low and low not in seen:
            seen.append(low)
    return seen


def _detect_language(text: str, requested: str = "auto") -> str:
    req = (requested or "auto").strip().lower()
    if req in ("id", "en"):
        return req
    low = (text or "").lower()
    en_hits = sum(
        1
        for w in (
            "requirements", "responsibilities", "qualifications",
            "apply", "send your cv", "resume", "hiring", "looking for",
        )
        if w in low
    )
    id_hits = sum(
        1
        for w in (
            "kualifikasi", "persyaratan", "kirim cv", "lamaran",
            "dibutuhkan", "loker", "lowongan", "pengalaman", "gaji",
        )
        if w in low
    )
    return "en" if en_hits > id_hits + 1 else "id"


def _guess_title_and_company(text: str, custom_title: str = "", custom_company: str = "") -> tuple[str, str]:
    title = (custom_title or "").strip()
    company = (custom_company or "").strip()
    lines = [ln.strip(" •-*#:\t") for ln in (text or "").splitlines() if ln.strip()]

    if not company:
        m_pt = re.search(r"\b(PT\.?\s+[A-Z][A-Za-z0-9 &.,\-]{2,45}|CV\.?\s+[A-Z][A-Za-z0-9 &.,\-]{2,40})", text or "")
        if m_pt:
            company = m_pt.group(1).strip(" .,-")

    if not title:
        m_pos = re.search(
            r"(?:posisi|position|role|dibutuhkan(?:\s+segera)?|hiring|we\s+are\s+hiring)\s*[:\-]\s*([A-Za-z0-9 /&()+.\-]{3,65})",
            text or "",
            re.IGNORECASE,
        )
        if m_pos:
            title = m_pos.group(1).strip(" .,-")
        elif lines:
            for ln in lines[:4]:
                if len(ln) <= 65 and "@" not in ln and not re.match(r"^lowongan\s+kerja", ln, re.IGNORECASE):
                    title = ln
                    break

    return title or "Staff / Specialist", company or "Perusahaan Tujuan"


def _build_local_email_draft(
    job_text: str,
    profile: Dict[str, Any],
    to_email: str,
    title: str,
    company: str,
    lang: str,
) -> Dict[str, str]:
    pinfo = profile.get("personal_info") or {}
    full_name = (pinfo.get("full_name") or profile.get("full_name") or "Kandidat").strip()
    phone = (pinfo.get("phone") or profile.get("phone") or "").strip()
    email = (pinfo.get("email") or profile.get("email") or "").strip()
    linkedin = (pinfo.get("linkedin_url") or profile.get("linkedin_url") or "").strip()
    portfolio = (pinfo.get("portfolio_url") or profile.get("portfolio_url") or "").strip()

    skills_raw = profile.get("skills") or []
    if isinstance(skills_raw, str):
        skills = [s.strip() for s in skills_raw.split(",") if s.strip()]
    else:
        skills = [str(s).strip() for s in skills_raw if str(s).strip()]
    top_skills = ", ".join(skills[:6]) if skills else "pengalaman relevan sesuai deskripsi pekerjaan"

    exps = profile.get("experiences") or []
    latest_role = ""
    if exps and isinstance(exps[0], dict):
        r = (exps[0].get("role") or exps[0].get("title") or "").strip()
        c = (exps[0].get("company") or "").strip()
        if r and c:
            latest_role = f"{r} di {c}" if lang == "id" else f"{r} at {c}"
        elif r:
            latest_role = r

    # Check if the job post requested a specific subject format
    m_sub = _SUBJECT_HINT_RE.search(job_text or "")
    if m_sub:
        hint = m_sub.group(1).strip().strip('"\'[]()')
        subject = hint
        for token, val in (
            ("nama lengkap", full_name),
            ("nama_lengkap", full_name),
            ("namalengkap", full_name),
            ("full name", full_name),
            ("fullname", full_name),
            ("nama", full_name),
            ("name", full_name),
            ("posisi", title),
            ("position", title),
            ("role", title),
        ):
            subject = re.sub(re.escape(token), val, subject, flags=re.IGNORECASE)
        if full_name.lower() not in subject.lower():
            subject = f"{title} - {full_name}"
    else:
        subject = (
            f"Application for {title} - {full_name}"
            if lang == "en"
            else f"Lamaran Kerja - {title} - {full_name}"
        )

    contact_lines = []
    if phone and "🔒" not in phone and "•" not in phone:
        contact_lines.append(f"WhatsApp/HP: {phone}" if lang == "id" else f"Phone/WhatsApp: {phone}")
    if email and "🔒" not in email and "•" not in email:
        contact_lines.append(f"Email: {email}")
    if linkedin:
        contact_lines.append(f"LinkedIn: {linkedin}")
    if portfolio:
        contact_lines.append(f"Portfolio: {portfolio}")
    contact_block = "\n".join(contact_lines)

    if lang == "en":
        exp_line = f"Most recently, I worked as {latest_role}, " if latest_role else ""
        body = (
            f"Dear Hiring Team at {company},\n\n"
            f"I am writing to apply for the {title} position. "
            f"{exp_line}I bring hands-on experience in {top_skills}, and I am excited about the opportunity to contribute directly to your team.\n\n"
            f"I have attached my updated ATS resume for your review. "
            f"I would welcome the chance to discuss how my background aligns with what you are looking for.\n\n"
            f"Best regards,\n{full_name}"
        )
    else:
        exp_line = f"Sebelumnya saya berpengalaman sebagai {latest_role}, " if latest_role else ""
        body = (
            f"Yth. Tim Rekrutmen / HRD {company},\n\n"
            f"Saya bermaksud melamar untuk posisi {title} yang sedang dibuka di {company}. "
            f"{exp_line}Saya memiliki keahlian utama di bidang {top_skills}, dan siap berkontribusi secara cepat untuk mendukung target tim Anda.\n\n"
            f"Bersama email ini saya lampirkan CV ATS terbaru sebagai bahan pertimbangan. "
            f"Besar harapan saya untuk dapat mengikuti tahap seleksi dan wawancara lebih lanjut.\n\n"
            f"Hormat saya,\n{full_name}"
        )

    if contact_block:
        body += f"\n{contact_block}"

    return {"to_email": to_email, "subject": subject, "body": body}


def build_compose_urls(to_email: str, subject: str, body: str) -> Dict[str, str]:
    to_q = quote((to_email or "").strip())
    su_q = quote((subject or "").strip())
    body_q = quote((body or "").strip())
    return {
        "gmail_compose_url": f"https://mail.google.com/mail/?view=cm&fs=1&to={to_q}&su={su_q}&body={body_q}",
        "mailto_url": f"mailto:{to_q}?subject={su_q}&body={body_q}",
    }


def draft_email_application(
    job_text: str,
    profile: Dict[str, Any],
    custom_to_email: str = "",
    custom_title: str = "",
    custom_company: str = "",
    language: str = "auto",
    api_key: str = "",
    user_id: Optional[str] = None,
    use_gemini: bool = True,
) -> Dict[str, Any]:
    raw_text = (job_text or "").strip()
    if len(raw_text) < 10 and not custom_to_email:
        raise ValueError("Tempel teks info lowongan (minimal 10 karakter) atau masukkan email HRD tujuan.")

    detected_emails = extract_emails_from_text(raw_text)
    to_email = (custom_to_email or "").strip() or (detected_emails[0] if detected_emails else "")
    title, company = _guess_title_and_company(raw_text, custom_title, custom_company)
    lang = _detect_language(raw_text, language)

    local_draft = _build_local_email_draft(raw_text, profile, to_email, title, company, lang)
    engine = "local_smart"

    if use_gemini and api_key:
        pinfo = profile.get("personal_info") or {}
        cand_summary = {
            "full_name": pinfo.get("full_name") or profile.get("full_name") or "",
            "summary": (profile.get("summary") or "")[:350],
            "skills": (profile.get("skills") or [])[:12],
            "experiences": [
                {
                    "role": e.get("role") or e.get("title") or "",
                    "company": e.get("company") or "",
                    "duration": e.get("duration") or e.get("period") or "",
                }
                for e in (profile.get("experiences") or [])[:3]
                if isinstance(e, dict)
            ],
            "linkedin": pinfo.get("linkedin_url") or profile.get("linkedin_url") or "",
            "portfolio": pinfo.get("portfolio_url") or profile.get("portfolio_url") or "",
        }
        lang_label = "Bahasa Indonesia formal namun natural" if lang == "id" else "concise, natural professional English"
        prompt = (
            "You are an Indonesian career copilot writing a concise job application email.\n"
            f"Write in {lang_label}.\n"
            "Extract the target HR email (if present), exact job title, company name, and follow any requested "
            "email Subject format written in the job post.\n"
            "Keep the email body to 3 short paragraphs (under 140 words), specific to the job requirements and candidate skills, "
            "with NO placeholder brackets like [Name] or [Company]. End with candidate's full name.\n\n"
            f"CANDIDATE JSON:\n{json.dumps(cand_summary, ensure_ascii=False)}\n\n"
            f"JOB POST TEXT:\n{raw_text[:2500]}\n\n"
            'Return ONLY valid JSON with keys: "to_email", "title", "company", "subject", "body".'
        )
        raw_ai = call_gemini_api(
            prompt=prompt,
            api_key=api_key,
            user_id=user_id,
            max_tokens=700,
            temperature=0.35,
            response_mime_type="application/json",
        )
        if raw_ai:
            try:
                cleaned = raw_ai.strip()
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL)
                parsed = json.loads(cleaned)
                if isinstance(parsed, dict) and parsed.get("subject") and parsed.get("body"):
                    to_email = (custom_to_email or parsed.get("to_email") or to_email).strip()
                    title = (custom_title or parsed.get("title") or title).strip()
                    company = (custom_company or parsed.get("company") or company).strip()
                    local_draft = {
                        "to_email": to_email,
                        "subject": str(parsed["subject"]).strip(),
                        "body": str(parsed["body"]).strip(),
                    }
                    engine = "gemini"
            except Exception:
                pass

    urls = build_compose_urls(local_draft["to_email"], local_draft["subject"], local_draft["body"])
    return {
        "to_email": local_draft["to_email"],
        "detected_emails": detected_emails,
        "title": title,
        "company": company,
        "language": lang,
        "subject": local_draft["subject"],
        "body": local_draft["body"],
        "gmail_compose_url": urls["gmail_compose_url"],
        "mailto_url": urls["mailto_url"],
        "engine": engine,
    }
