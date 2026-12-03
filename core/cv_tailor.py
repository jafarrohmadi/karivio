"""
core/cv_tailor.py
AI CV Tailoring & ATS Resume Builder Engine for Karivio.
- Analyzes Job Description vs Candidate Profile
- Calculates ATS Match Score (Before & After Tailoring)
- Extracts Matched & Missing Keywords
- Renders 100% ATS-parseable A4 HTML templates (Classic & Modern) ready for PDF export
"""

import re
import json
import html
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from core.templating import render_template

# Curated cross-industry ATS skill dictionary (Indonesia & Global)
KNOWN_ATS_KEYWORDS = [
    # Finance, Accounting & Tax
    "general ledger", "buku besar", "accounts payable", "accounts receivable", "hutang", "piutang",
    "rekonsiliasi bank", "bank reconciliation", "laporan keuangan", "financial statement", "financial reporting",
    "psak", "ifrs", "pajak", "perpajakan", "tax", "pph 21", "pph 23", "pph 25", "pph 29", "ppn",
    "e-faktur", "efaktur", "e-bupot", "ebupot", "djp online", "brevet a", "brevet b", "brevet a/b",
    "payroll", "penggajian", "bpjs", "audit", "internal audit", "external audit", "jurnal", "journal entries",
    "petty cash", "kas kecil", "cash flow", "arus kas", "budgeting", "forecasting", "cost accounting",
    "accurate", "zahir", "sap", "oracle", "myob", "jurnal.id", "xero", "quickbooks", "erp", "netsuite",
    "month-end closing", "closing bulanan", "invoicing", "faktur pajak", "spt masa", "spt tahunan",
    # Office & Data
    "microsoft excel", "excel", "vlookup", "pivot table", "microsoft office", "microsoft word",
    "powerpoint", "google sheets", "sql", "python", "power bi", "tableau", "data analysis",
    # Tech & Product
    "javascript", "typescript", "react", "next.js", "node.js", "golang", "java", "postgresql",
    "mysql", "docker", "kubernetes", "aws", "gcp", "git", "rest api", "agile", "scrum", "jira", "figma",
    # Business, HR, Marketing, Admin
    "recruitment", "onboarding", "hris", "kpi", "okr", "digital marketing", "seo", "sem", "google ads",
    "meta ads", "copywriting", "crm", "salesforce", "hubspot", "project management", "administration",
    "administrasi", "komunikasi", "leadership", "problem solving", "analytical thinking", "detail-oriented",
    "bahasa inggris", "english",
]


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def _get_personal(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Unifies flat DB candidate_profile fields and nested personal_info dict."""
    nested = profile.get("personal_info") if isinstance(profile.get("personal_info"), dict) else {}
    merged = {}
    for k in ("full_name", "first_name", "last_name", "headline", "email", "phone", "city", "country", "about", "linkedin"):
        merged[k] = nested.get(k) or profile.get(k) or ""
    if not merged["full_name"]:
        merged["full_name"] = f"{merged['first_name']} {merged['last_name']}".strip()
    return merged


def _profile_corpus(profile: Dict[str, Any]) -> str:
    p = _get_personal(profile)
    parts = [
        p.get("headline", ""),
        p.get("about", ""),
        profile.get("summary", ""),
        " ".join(str(s) for s in (profile.get("skills") or [])),
    ]
    for exp in (profile.get("experiences") or []):
        if isinstance(exp, dict):
            parts.extend([exp.get("title"), exp.get("company"), exp.get("description")])
    for edu in (profile.get("education") or []):
        if isinstance(edu, dict):
            parts.extend([edu.get("degree"), edu.get("field_of_study"), edu.get("school")])
    return _normalize(" ".join(_as_text(x) for x in parts))


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return " ".join(_as_text(v) for v in value)
    return str(value)


def keyword_in_text(keyword: str, text: str) -> bool:
    """Whole-word match, so "excel" does not count inside "excellent" or "java" inside "javascript"."""
    low = (keyword or "").lower().strip()
    if not low:
        return False
    return re.search(r"(?<![a-z0-9])" + re.escape(low) + r"(?![a-z0-9])", (text or "").lower()) is not None


def extract_jd_keywords(job_description: str, job_title: str = "") -> List[str]:
    """Extracts prioritized ATS keywords from a job description and job title."""
    combined = _normalize(f"{job_title} {job_description}")
    if not combined:
        return []

    found: List[str] = []
    seen = set()
    for kw in KNOWN_ATS_KEYWORDS:
        pattern = r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])"
        if re.search(pattern, combined, flags=re.IGNORECASE):
            if kw not in seen:
                seen.add(kw)
                found.append(kw)

    # Also extract capitalized acronyms / tools (e.g., SAP, ERP, PSAK, SQL, IFRS, ODOO)
    for token in re.findall(r"\b[A-Z][A-Z0-9/+&.-]{1,10}\b", f"{job_title} {job_description}"):
        low = token.lower()
        if low in {"pt", "tbk", "cv", "idr", "rp", "hr", "hrd", "wfo", "wfh", "s1", "d3", "min", "max", "dan", "the", "and", "for"}:
            continue
        if low not in seen and len(low) >= 2:
            seen.add(low)
            found.append(token)

    return found[:24]


def _display_kw(kw: str) -> str:
    acronyms = {"sap", "erp", "sql", "psak", "ifrs", "ppn", "pph 21", "pph 23", "pph 25", "pph 29",
                "bpjs", "myob", "aws", "gcp", "seo", "sem", "crm", "kpi", "okr", "hris", "djp online",
                "e-faktur", "e-bupot", "spt masa", "spt tahunan", "rest api"}
    low = kw.lower()
    if low in acronyms:
        return kw.upper() if low not in {"e-faktur", "e-bupot", "djp online", "spt masa", "spt tahunan", "pph 21", "pph 23", "pph 25", "pph 29"} else kw.title().replace("Pph", "PPh").replace("Djp", "DJP").replace("Spt", "SPT")
    if kw.isupper():
        return kw
    return kw.title()


def _enhance_with_gemini(
    api_key: str,
    job_title: str,
    company: str,
    job_description: str,
    matched_keywords: List[str],
    tailored: Dict[str, Any],
) -> Tuple[Dict[str, Any], bool]:
    """Optional Gemini 2.5 Flash rewrite for more natural, impact-driven ATS summary & bullets."""
    if not api_key or len(api_key.strip()) < 10 or not job_description.strip():
        return tailored, False
    try:
        from core.ai_drafter import call_gemini_api
        exp_payload = [
            {"title": e.get("title", ""), "company": e.get("company", ""), "bullets": e.get("bullets", [])}
            for e in (tailored.get("experiences") or [])[:4]
        ]
        prompt = (
            "Anda adalah pakar penulisan CV ATS (format Resume.com). "
            "Sesuaikan headline, ringkasan profesional (maks 3 kalimat), dan bullet points pengalaman kerja kandidat "
            "agar relevan dengan lowongan berikut TANPA mengarang perusahaan, gelar, atau pengalaman palsu.\n\n"
            f"Target Posisi: {job_title}\n"
            f"Perusahaan: {company}\n"
            f"Kata Kunci ATS Cocok: {', '.join(matched_keywords[:12])}\n"
            f"Deskripsi Lowongan:\n{job_description[:1200]}\n\n"
            f"Data CV Saat Ini (JSON):\n{json.dumps({'headline': tailored.get('headline'), 'summary': tailored.get('summary'), 'experiences': exp_payload}, ensure_ascii=False)}\n\n"
            "Balas HANYA dengan JSON valid (tanpa markdown code fence) berformat:\n"
            '{"headline": "...", "summary": "...", "experiences": [{"bullets": ["...", "..."]}]}'
        )
        raw = call_gemini_api(api_key.strip(), prompt)
        if not raw:
            return tailored, False
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.IGNORECASE | re.DOTALL)
        parsed = json.loads(cleaned)
        updated = dict(tailored)
        if isinstance(parsed.get("headline"), str) and parsed["headline"].strip():
            updated["headline"] = parsed["headline"].strip()
        if isinstance(parsed.get("summary"), str) and len(parsed["summary"].strip()) > 30:
            updated["summary"] = parsed["summary"].strip()
        if isinstance(parsed.get("experiences"), list):
            new_exps = []
            for idx, orig in enumerate(tailored.get("experiences") or []):
                item = dict(orig)
                if idx < len(parsed["experiences"]):
                    b = parsed["experiences"][idx].get("bullets")
                    if isinstance(b, list) and b:
                        item["bullets"] = [str(x).strip("•-* ") for x in b if str(x).strip()][:5]
                new_exps.append(item)
            updated["experiences"] = new_exps
        return updated, True
    except Exception:
        return tailored, False


def analyze_and_tailor_cv(
    profile: Dict[str, Any],
    job_title: str = "",
    company: str = "",
    job_description: str = "",
    extra_keywords: List[str] = None,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Analyzes CV against a job description and generates tailored ATS content
    without fabricating false experience.
    """
    p = _get_personal(profile)
    exps = [e for e in (profile.get("experiences", []) or []) if isinstance(e, dict)]
    raw_skills = profile.get("skills") or []
    if isinstance(raw_skills, str):
        raw_skills = re.split(r"[,;\n]+", raw_skills)
    skills = [str(s).strip() for s in raw_skills if str(s).strip()]
    corpus = _profile_corpus(profile)

    jd_keywords = extract_jd_keywords(job_description, job_title)
    matched: List[str] = []
    missing: List[str] = []

    for kw in jd_keywords:
        if keyword_in_text(kw, corpus):
            matched.append(_display_kw(kw))
        else:
            missing.append(_display_kw(kw))

    # Calculate baseline ATS match score
    if jd_keywords:
        raw_ratio = len(matched) / len(jd_keywords)
        before_score = max(35, min(96, int(round(38 + raw_ratio * 58))))
    else:
        before_score = 78

    # Optional user-confirmed keywords to inject into skills
    added = [str(k).strip() for k in (extra_keywords or []) if str(k).strip()]
    added_low = {k.lower() for k in added}

    # Re-order skills so JD-matched skills appear first (ATS priority)
    matched_low = {m.lower() for m in matched}
    prioritized_skills: List[str] = []
    other_skills: List[str] = []
    seen_skills = set()

    for s in skills + added:
        sl = s.lower()
        if sl in seen_skills:
            continue
        seen_skills.add(sl)
        if any(m in sl or sl in m for m in matched_low | added_low):
            prioritized_skills.append(s)
        else:
            other_skills.append(s)

    tailored_skills = (prioritized_skills + other_skills)[:18]

    # Years of experience estimate
    start_years = []
    for e in exps:
        try:
            y = int(str(e.get("start_year", "")).strip())
            if 1980 <= y <= 2030:
                start_years.append(y)
        except Exception:
            pass
    # No dated experience means no years claim at all: inventing "3+ tahun" puts a false fact on the CV.
    exp_years = max(1, datetime.now().year - min(start_years)) if start_years else 0
    m_hl = re.search(r"(\d+)\+?\s*(years|tahun)", p.get("headline", ""), flags=re.IGNORECASE)
    if m_hl:
        exp_years = max(exp_years, int(m_hl.group(1)))
    years_tag = f" | {exp_years}+ Tahun Pengalaman" if exp_years else ""
    years_phrase = f"pengalaman {exp_years}+ tahun" if exp_years else "fondasi"

    # Tailored Headline
    base_headline = p.get("headline", "").strip() or "Profesional Berpengalaman"
    target_role = job_title.strip()
    if target_role and target_role.lower() not in base_headline.lower():
        top_tags = " • ".join((matched[:3] or tailored_skills[:3]))
        tailored_headline = f"{target_role}{years_tag}" + (f" • {top_tags}" if top_tags else "")
    else:
        tailored_headline = base_headline

    # Tailored Summary
    base_about = (profile.get("summary") or p.get("about") or "").strip()
    top_focus = ", ".join((matched[:4] or tailored_skills[:4]))
    if target_role:
        comp_phrase = f" di {company.strip()}" if company.strip() else ""
        tailored_summary = (
            f"Profesional {target_role} dengan {years_phrase} yang teruji dalam "
            f"{top_focus or 'operasional dan pelaporan strategis'}. "
            f"{base_about if base_about and len(base_about) > 30 else 'Terbiasa bekerja teliti, terstruktur, dan tepat waktu untuk mendukung target tim.'} "
            f"Siap berkontribusi langsung dalam peran {target_role}{comp_phrase} dengan standar akurasi tinggi."
        )
    else:
        tailored_summary = base_about or (
            (f"Profesional berpengalaman {exp_years}+ tahun" if exp_years else "Profesional")
            + f" dengan keahlian inti di {top_focus or 'bidang terkait'}."
        )

    # Polish experience bullet points (clean formatting + prioritize relevant bullets)
    tailored_experiences = []
    for exp in exps:
        raw_desc = _as_text(exp.get("description")).strip()
        raw_lines = [ln.strip("•-* \t") for ln in re.split(r"[\n;]+", raw_desc) if ln.strip("•-* \t")]
        if not raw_lines and raw_desc:
            raw_lines = [raw_desc]
        # Sort bullets so bullets containing matched keywords come first
        if matched_low:
            raw_lines.sort(key=lambda ln: sum(1 for m in matched_low if m in ln.lower()), reverse=True)
        tailored_experiences.append({
            "title": exp.get("title", ""),
            "company": exp.get("company", ""),
            "location": exp.get("location", ""),
            "period": _format_period(exp),
            "bullets": raw_lines[:5],
        })

    # Projected after score
    new_matched_count = len(matched) + len([a for a in added if any(a.lower() == mk.lower() for mk in missing)])
    if jd_keywords:
        boosted_ratio = min(1.0, (new_matched_count + 1.5) / len(jd_keywords))
        after_score = max(before_score + 6, min(98, int(round(48 + boosted_ratio * 50))))
    else:
        after_score = min(95, before_score + 10)
    # A score is a percentage: a CV that already starts at the top (96) used to come out at 102%.
    after_score = min(99, after_score)
    before_score = min(before_score, after_score - 1)

    tailored_obj = {
        "job_title": target_role,
        "company": company.strip(),
        "headline": tailored_headline,
        "summary": tailored_summary,
        "skills": tailored_skills,
        "experiences": tailored_experiences,
    }
    tailored_obj, used_gemini = _enhance_with_gemini(
        api_key=api_key or "",
        job_title=target_role,
        company=company.strip(),
        job_description=job_description,
        matched_keywords=matched,
        tailored=tailored_obj,
    )

    return {
        "before_score": before_score,
        "after_score": after_score,
        "ai_engine": "gemini-2.5-flash" if used_gemini else "local-ats",
        "matched_keywords": matched,
        "missing_keywords": [m for m in missing if m.lower() not in added_low],
        "tailored": tailored_obj,
    }


def _format_period(exp: Dict[str, Any]) -> str:
    sm = exp.get("start_month", "")
    sy = exp.get("start_year", "")
    start = f"{sm} {sy}".strip()
    if exp.get("is_current"):
        end = "Sekarang"
    else:
        em = exp.get("end_month", "")
        ey = exp.get("end_year", "")
        end = f"{em} {ey}".strip() or "Sekarang"
    return f"{start} – {end}" if start else end


def _esc(val: Any) -> str:
    return html.escape(str(val or "").strip())


def render_ats_cv_html(profile: Dict[str, Any], tailored: Dict[str, Any], template: str = "resume_com") -> str:
    """
    Renders a single-column, 100% ATS-parseable A4 HTML resume.
    Templates:
      - resume_com (default): Official Resume.com / Indeed clean ATS format with 3-column skills grid
      - classic: Harvard serif classic
      - modern: Modern executive accent
    """
    p = _get_personal(profile)
    edus = profile.get("education", []) or []

    full_name = p.get("full_name") or "Nama Kandidat"
    headline = tailored.get("headline") or p.get("headline") or ""
    summary = tailored.get("summary") or profile.get("summary") or p.get("about") or ""
    skills = tailored.get("skills") or profile.get("skills") or []
    experiences = tailored.get("experiences") or []

    tpl = (template or "resume_com").lower()
    is_resume_com = tpl == "resume_com"
    is_modern = tpl == "modern"

    contact_parts = [x for x in [p.get("city"), p.get("phone"), p.get("email"), p.get("linkedin")] if x and str(x).strip()]
    contact_sep = "  •  " if is_resume_com else "  |  "
    contact_line = contact_sep.join(_esc(c) for c in contact_parts)

    accent = "#111827" if is_resume_com else ("#2563EB" if is_modern else "#0F172A")
    font_family = (
        "'Calibri', 'Helvetica Neue', Arial, -apple-system, sans-serif" if is_resume_com
        else ("'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif" if is_modern
              else "Georgia, 'Times New Roman', serif")
    )
    header_align = "left" if (is_resume_com or is_modern) else "center"
    sec_border = "1.5px solid #1F2937" if is_resume_com else (f"2px solid {accent}" if is_modern else "1px solid #0F172A")

    exp_html_parts = []
    for exp in experiences:
        bullets_html = "".join(f"<li>{_esc(b)}</li>" for b in (exp.get("bullets") or []))
        if is_resume_com:
            exp_html_parts.append(f"""
            <div class="item">
              <div class="item-head">
                <div class="role">{_esc(exp.get('title'))}</div>
                <div class="meta">{_esc(exp.get('period'))}</div>
              </div>
              <div class="submeta"><strong>{_esc(exp.get('company'))}</strong>{f' — {_esc(exp.get("location"))}' if exp.get('location') else ''}</div>
              {f'<ul class="bullets">{bullets_html}</ul>' if bullets_html else ''}
            </div>
            """)
        else:
            exp_html_parts.append(f"""
            <div class="item">
              <div class="item-head">
                <div>
                  <span class="role">{_esc(exp.get('title'))}</span>
                  <span class="sep"> — </span>
                  <span class="org">{_esc(exp.get('company'))}</span>
                </div>
                <div class="meta">{_esc(exp.get('period'))}</div>
              </div>
              {f'<div class="submeta">{_esc(exp.get("location"))}</div>' if exp.get('location') else ''}
              {f'<ul class="bullets">{bullets_html}</ul>' if bullets_html else ''}
            </div>
            """)

    edu_html_parts = []
    for edu in edus:
        period = f"{edu.get('start_year', '')} – {edu.get('end_year', '')}".strip(" –")
        grade = f" • IPK: {edu.get('grade')}" if edu.get("grade") else ""
        if is_resume_com:
            edu_html_parts.append(f"""
            <div class="item">
              <div class="item-head">
                <div class="role">{_esc(edu.get('degree'))} {_esc(edu.get('field_of_study'))}</div>
                <div class="meta">{_esc(period)}</div>
              </div>
              <div class="submeta">{_esc(edu.get('school'))}{_esc(grade)}</div>
            </div>
            """)
        else:
            edu_html_parts.append(f"""
            <div class="item">
              <div class="item-head">
                <div>
                  <span class="role">{_esc(edu.get('school'))}</span>
                </div>
                <div class="meta">{_esc(period)}</div>
              </div>
              <div class="submeta">{_esc(edu.get('degree'))} {_esc(edu.get('field_of_study'))}{_esc(grade)}</div>
            </div>
            """)

    if is_resume_com:
        skills_section_body = '<ul class="skills-grid">' + "".join(f"<li>{_esc(s)}</li>" for s in skills) + "</ul>"
    else:
        skills_section_body = f'<p class="skills">{", ".join(_esc(s) for s in skills)}</p>'

    return render_template(
        "cv/ats_resume.html",
        accent=accent,
        font_family=font_family,
        header_align=header_align,
        is_resume_com=is_resume_com,
        sec_border=sec_border,
        expr_1=_esc(full_name),
        expr_2=_esc(full_name),
        expr_3=f'<div class="headline">{_esc(headline)}</div>' if headline else '',
        expr_4=f'<div class="contact">{contact_line}</div>' if contact_line else '',
        expr_5=f'<section><h2>{"Professional Summary" if is_resume_com else "Ringkasan Profesional"}</h2><p class="summary">{_esc(summary)}</p></section>' if summary else '',
        expr_6=f'<section><h2>{"Work Experience" if is_resume_com else "Pengalaman Kerja"}</h2>{"".join(exp_html_parts)}</section>' if exp_html_parts else '',
        expr_7=f'<section><h2>{"Education" if is_resume_com else "Pendidikan"}</h2>{"".join(edu_html_parts)}</section>' if edu_html_parts else '',
        expr_8=f'<section><h2>{"Skills" if is_resume_com else "Keahlian &amp; Kompetensi"}</h2>{skills_section_body}</section>' if skills else '',
    )
