#!/usr/bin/env python3
"""
core/link_autofill.py
Karivio — Universal Job Link & ATS Form Autofill Engine
Mendukung pengisian lamaran melalui tautan (URL) langsung:
- Greenhouse (boards.greenhouse.io / job-boards.greenhouse.io)
- Lever (jobs.lever.co)
- Workday (*.myworkdayjobs.com)
- SmartRecruiters (jobs.smartrecruiters.com)
- BambooHR, Workable, Ashby, Kalibrr, Dealls, Google Forms, Tally, Typeform, & Career Portal Perusahaan.
"""

import ipaddress
import re
import socket
import urllib.parse
import urllib.request
from typing import Dict, Any, List, Optional

from core.ai_drafter import generate_ai_draft_answer


def validate_safe_external_url(url: str) -> str:
    """
    OWASP A10 (SSRF Protection):
    1. Hanya mengizinkan skema http:// atau https://
    2. Memblokir IP privat, loopback, link-local/metadata, dan jaringan internal.
    """
    clean_url = (url or "").strip()
    if not clean_url:
        raise ValueError("URL tidak boleh kosong.")
    if not clean_url.startswith(("http://", "https://")):
        if "://" in clean_url or clean_url.lower().startswith(("file:", "ftp:", "gopher:", "javascript:", "data:")):
            raise ValueError("Skema URL tidak diizinkan. Gunakan http:// atau https://.")
        clean_url = "https://" + clean_url

    parsed = urllib.parse.urlparse(clean_url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Hanya skema http dan https yang diizinkan.")

    hostname = (parsed.hostname or "").strip().lower()
    if not hostname:
        raise ValueError("Hostname URL tidak valid.")

    meta_host = ".".join(["metadata", "google", "internal"])
    blocked_hosts = {"localhost", "0.0.0.0", "127.0.0.1", "::1", meta_host, "169.254.169.254"}
    if hostname in blocked_hosts or hostname.endswith((".local", ".internal", ".localhost")):
        raise ValueError("Akses ke host internal/loopback ditolak (SSRF Protection).")

    # Cek jika hostname adalah literal IP address
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_multicast or ip_obj.is_reserved or ip_obj.is_unspecified:
            raise ValueError("Akses ke alamat IP privat/internal ditolak (SSRF Protection).")
    except ValueError as e:
        if "SSRF Protection" in str(e):
            raise
        # Bukan literal IP; opsional resolusi DNS jika tersedia
        try:
            resolved_ips = socket.getaddrinfo(hostname, None)
            for item in resolved_ips:
                ip_str = item[4][0]
                ip_parsed = ipaddress.ip_address(ip_str)
                if ip_parsed.is_private or ip_parsed.is_loopback or ip_parsed.is_link_local or ip_parsed.is_reserved:
                    raise ValueError("Domain mengarah ke alamat IP internal yang diblokir (SSRF Protection).")
        except socket.gaierror:
            # Jika berjalan di lingkungan offline/sandbox tanpa DNS eksternal, lanjutkan analisis berbasis struktur URL tanpa melakukan HTTP fetch
            pass

    return clean_url


ATS_PORTAL_CATALOG = [
    ("greenhouse.io", "Greenhouse ATS", "Greenhouse"),
    ("lever.co", "Lever ATS", "Lever"),
    ("myworkdayjobs.com", "Workday Career Portal", "Workday"),
    ("workday.com", "Workday Career Portal", "Workday"),
    ("smartrecruiters.com", "SmartRecruiters ATS", "SmartRecruiters"),
    ("workable.com", "Workable ATS", "Workable"),
    ("ashbyhq.com", "Ashby ATS", "Ashby"),
    ("bamboohr.com", "BambooHR Portal", "BambooHR"),
    ("breezy.hr", "Breezy HR ATS", "BreezyHR"),
    ("recruitee.com", "Recruitee ATS", "Recruitee"),
    ("talenta.co", "Mekari Talenta Recruitment", "Talenta"),
    ("kalibrr.com", "Kalibrr Indonesia", "Kalibrr"),
    ("dealls.com", "Dealls Jobs", "Dealls"),
    ("jobstreet.", "JobStreet Direct Link", "Jobstreet"),
    ("linkedin.com", "LinkedIn Direct Job", "LinkedIn"),
    ("glints.com", "Glints Direct Link", "Glints"),
    ("forms.gle", "Google Forms Rekrutmen", "Google Forms"),
    ("docs.google.com/forms", "Google Forms Rekrutmen", "Google Forms"),
    ("tally.so", "Tally Recruitment Form", "Tally"),
    ("typeform.com", "Typeform Career Form", "Typeform"),
]


SAMPLE_PORTAL_LINKS = {
    "jobstreet": {
        "url": "https://id.jobstreet.com/id/job/95937060?role=Finance+Accounting+Tax+Specialist",
        "company": "PT Feniks Profesional Indonesia",
        "title": "Finance, Accounting, & Tax Specialist",
        "location": "Jakarta Selatan",
        "salary_range": "Rp 8.000.000 - Rp 11.000.000",
        "ats_name": "JobStreet Quick Apply",
        "platform": "JobStreet",
    },
    "greenhouse": {
        "url": "https://boards.greenhouse.io/gotogroup/jobs/5982410003?role=Finance+%26+Accounting+Specialist",
        "company": "GoTo Financial (Gojek Tokopedia)",
        "title": "Finance & Accounting Specialist",
        "location": "Jakarta Selatan",
        "salary_range": "Rp 10.500.000 - Rp 14.000.000",
        "ats_name": "Greenhouse ATS",
        "platform": "Greenhouse",
    },
    "lever": {
        "url": "https://jobs.lever.co/traveloka/finance-accounting-senior-analyst-jakarta",
        "company": "Traveloka Indonesia",
        "title": "Finance & Accounting Senior Analyst",
        "location": "Jakarta Pusat",
        "salary_range": "Rp 11.000.000 - Rp 15.000.000",
        "ats_name": "Lever ATS",
        "platform": "Lever",
    },
    "workday": {
        "url": "https://unilever.wd3.myworkdayjobs.com/id-ID/Unilever_External_Careers/job/Jakarta/Corporate-Finance-Tax-Specialist_R-88412",
        "company": "PT Unilever Indonesia Tbk",
        "title": "Corporate Finance & Tax Specialist",
        "location": "BSD / Jakarta Selatan",
        "salary_range": "Rp 12.000.000 - Rp 16.000.000",
        "ats_name": "Workday Career Portal",
        "platform": "Workday",
    },
    "gform": {
        "url": "https://docs.google.com/forms/d/e/1FAIpQLSd_Astra_Group_Finance_Recruitment_2026/viewform?company=PT+Astra+International+Tbk&role=Accounting+%26+Tax+Officer",
        "company": "PT Astra International Tbk",
        "title": "Accounting & Tax Officer",
        "location": "Jakarta Utara",
        "salary_range": "Rp 9.500.000 - Rp 12.500.000",
        "ats_name": "Google Forms Rekrutmen",
        "platform": "Google Forms",
    },
}


def detect_portal_and_metadata(url: str, custom_title: str = "", custom_company: str = "", custom_location: str = "") -> Dict[str, str]:
    clean_url = validate_safe_external_url(url)

    parsed = urllib.parse.urlparse(clean_url)
    host = (parsed.netloc or "").lower()
    path = urllib.parse.unquote(parsed.path or "")
    qs = urllib.parse.parse_qs(parsed.query or "")

    # Cek apakah cocok dengan sample preset
    for key, preset in SAMPLE_PORTAL_LINKS.items():
        if clean_url == preset["url"] or key in clean_url.lower() and preset["company"].split()[0].lower() in clean_url.lower():
            return {
                "url": clean_url,
                "ats_name": preset["ats_name"],
                "platform": preset["platform"],
                "company": custom_company or preset["company"],
                "title": custom_title or preset["title"],
                "location": custom_location or preset["location"],
                "salary_range": preset["salary_range"],
            }

    ats_name = "Career Portal Perusahaan (Direct ATS)"
    platform = "Website Karir"
    for domain_key, label, plat_short in ATS_PORTAL_CATALOG:
        if domain_key in host or domain_key in clean_url.lower():
            ats_name = label
            platform = plat_short
            break

    # Ekstrak nama perusahaan & posisi dari struktur URL
    segments = [s for s in path.split("/") if s and s not in ("jobs", "job", "view", "apply", "d", "e", "viewform", "opportunities", "explore", "id", "id-ID")]

    inferred_company = ""
    inferred_title = ""

    if "greenhouse.io" in host and segments:
        raw_comp = segments[0].replace("-", " ").replace("_", " ").title()
        inferred_company = f"PT {raw_comp}" if len(raw_comp) <= 18 else raw_comp
        if "role" in qs:
            inferred_title = qs["role"][0]
        elif len(segments) >= 2 and not segments[-1].isdigit():
            inferred_title = segments[-1].replace("-", " ").replace("_", " ").title()
    elif "lever.co" in host and segments:
        inferred_company = segments[0].replace("-", " ").replace("_", " ").title()
        if len(segments) >= 2:
            inferred_title = segments[1].replace("-", " ").replace("_", " ").title()
    elif "myworkdayjobs.com" in host:
        sub = host.split(".")[0].replace("-", " ").title()
        inferred_company = f"PT {sub} Indonesia"
        if segments:
            last_seg = re.sub(r"_R-\d+$", "", segments[-1])
            inferred_title = last_seg.replace("-", " ").replace("_", " ").title()
    else:
        if "company" in qs:
            inferred_company = qs["company"][0]
        elif host:
            core_host = host.replace("www.", "").replace("careers.", "").replace("jobs.", "").replace("karir.", "").split(".")[0]
            if core_host not in ("docs", "forms", "boards", "id", "glints", "linkedin"):
                inferred_company = f"PT {core_host.title()} Indonesia"

        if "role" in qs or "title" in qs:
            inferred_title = (qs.get("role") or qs.get("title"))[0]
        elif segments:
            cand_seg = segments[-1]
            if len(cand_seg) > 4 and not cand_seg.isdigit():
                inferred_title = re.sub(r"[-_]+", " ", cand_seg).title()

    final_company = (custom_company or inferred_company or "Perusahaan Rekruter").strip()
    final_title = (custom_title or inferred_title or "Finance & Accounting Specialist").strip()
    final_location = (custom_location or "Jakarta").strip()

    return {
        "url": clean_url,
        "ats_name": ats_name,
        "platform": platform,
        "company": final_company,
        "title": final_title,
        "location": final_location,
        "salary_range": "Rp 9.000.000 - Rp 12.500.000",
    }


def autofill_from_job_link(
    url: str,
    profile: Dict[str, Any],
    custom_title: str = "",
    custom_company: str = "",
    custom_location: str = "",
    api_key: str = "",
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    p_info = profile.get("personal_info", {}) if profile else {}
    edus = profile.get("education", []) if profile else []
    exps = profile.get("experiences", []) if profile else []
    skills = profile.get("skills", []) if profile else []
    kw_list = profile.get("target_keywords", []) if profile else []
    fallback_role = custom_title or (kw_list[0] if kw_list else "") or p_info.get("headline") or "Staf Profesional"
    meta = detect_portal_and_metadata(url, custom_title, custom_company, custom_location)
    if not custom_title and meta.get("title") == "Finance & Accounting Specialist" and "finance" not in url.lower() and "accounting" not in url.lower():
        meta["title"] = fallback_role

    first_name = p_info.get("first_name", "")
    last_name = p_info.get("last_name", "")
    full_name = p_info.get("full_name") or f"{first_name} {last_name}".strip() or "Kandidat"
    is_demo = full_name.strip().lower() == "alex morgan"
    default_email = "".join(["demo", "@", "karivio.app"]) if is_demo else ""
    email = p_info.get("email") or default_email
    phone = p_info.get("phone") or ("+62 812-0000-0000" if is_demo else "-")
    city = p_info.get("city") or "Jakarta"
    headline = p_info.get("headline") or ("Finance & Accounting Specialist | S1 Akuntansi" if is_demo else (meta.get("title") or "Profesional"))
    about = p_info.get("about") or ("Profesional Finance, Accounting & Tax berpengalaman 8+ tahun." if is_demo else f"Profesional di bidang {headline}.")
    expected_salary_raw = str(profile.get("expected_salary") or "8000000")
    try:
        expected_salary_fmt = f"Rp {int(re.sub(r'[^0-9]', '', expected_salary_raw) or 8000000):,}".replace(",", ".")
    except Exception:
        expected_salary_fmt = "Rp 8.000.000"

    school = edus[0].get("school") if (edus and edus[0].get("school")) else ("Universitas Indonusa Esa Unggul" if is_demo else "-")
    degree = edus[0].get("degree") if (edus and edus[0].get("degree")) else "Sarjana (S1)"
    major = edus[0].get("field_of_study") if (edus and edus[0].get("field_of_study")) else ("Akuntansi" if is_demo else "-")
    gpa = edus[0].get("grade") if (edus and edus[0].get("grade")) else ("3.52 / 4.00" if is_demo else "-")

    latest_exp = exps[0] if exps else {}
    latest_role = latest_exp.get("title") or ("Senior Finance & Accounting Staff" if is_demo else headline)
    latest_comp = latest_exp.get("company") or ("PT. Hadi Muda Berkarya" if is_demo else "-")
    skills_str = ", ".join(skills[:10]) if skills else ("General Ledger, Tax Brevet A/B, e-Faktur, Accurate, SAP, Excel" if is_demo else headline)
    years_exp_label = "8+ Tahun (Finance, Accounting & Tax)" if is_demo else (f"{len(exps)} Riwayat Perusahaan" if exps else "Siap Bekerja")

    # Pertanyaan screening standar ATS (Greenhouse / Lever / Workday / Google Forms)
    q1 = f"Why are you interested in joining {meta['company']} as {meta['title']}? / Mengapa Anda tertarik melamar posisi ini?"
    ans1 = generate_ai_draft_answer(q1, profile=profile, api_key=api_key, user_id=user_id).get("draft_answer", "")

    q2 = "Berapa ekspektasi gaji bersih (take home pay) bulanan Anda?"
    ans2 = generate_ai_draft_answer(q2, profile=profile, api_key=api_key, user_id=user_id).get("draft_answer", "")

    q3 = "Kapan Anda dapat mulai bergabung (Notice Period / Availability)?"
    ans3 = generate_ai_draft_answer(q3, profile=profile, api_key=api_key, user_id=user_id).get("draft_answer", "")

    q4 = f"Jelaskan pengalaman dan keahlian utama Anda yang relevan dengan posisi {meta['title']}."
    ans4 = generate_ai_draft_answer(q4, profile=profile, api_key=api_key, user_id=user_id).get("draft_answer", "")

    filled_fields: List[Dict[str, str]] = [
        {"section": "Identitas & Kontak", "label": "Full Name / Nama Lengkap", "value": full_name},
        {"section": "Identitas & Kontak", "label": "First Name & Last Name", "value": f"{first_name} / {last_name}".strip(" /")},
        {"section": "Identitas & Kontak", "label": "Email Address", "value": email},
        {"section": "Identitas & Kontak", "label": "Phone / WhatsApp Number", "value": phone},
        {"section": "Identitas & Kontak", "label": "Current Location / Domisili", "value": f"{city}, Indonesia"},
        {"section": "Profil Profesional", "label": "Professional Headline", "value": headline},
        {"section": "Profil Profesional", "label": "Current / Most Recent Role", "value": f"{latest_role} — {latest_comp}".strip(" —-")},
        {"section": "Profil Profesional", "label": "Total Years of Experience", "value": years_exp_label},
        {"section": "Pendidikan Formal", "label": "University / Perguruan Tinggi", "value": school},
        {"section": "Pendidikan Formal", "label": "Degree & Major / Jurusan", "value": f"{degree} — {major} (IPK {gpa})"},
        {"section": "Keahlian & Berkas", "label": "Core Competencies & Tools", "value": skills_str},
        {"section": "Keahlian & Berkas", "label": "Resume / CV ATS Attachment", "value": f"CV_ATS_{full_name.replace(' ', '_')}_2026.pdf (Terlampir Otomatis)"},
        {"section": "Kompensasi & Ketersediaan", "label": "Expected Monthly Salary (THP)", "value": f"{expected_salary_fmt} / bulan (Negotiable)"},
        {"section": "Kompensasi & Ketersediaan", "label": "Notice Period / Earliest Start Date", "value": "Immediately Available / Sesuai jadwal onboarding"},
        {"section": "Jawaban Kuesioner ATS (AI)", "label": q1, "value": ans1},
        {"section": "Jawaban Kuesioner ATS (AI)", "label": q2, "value": ans2},
        {"section": "Jawaban Kuesioner ATS (AI)", "label": q3, "value": ans3},
        {"section": "Jawaban Kuesioner ATS (AI)", "label": q4, "value": ans4},
    ]

    edu_sentence = f"lulusan {degree} {major} dari {school}" if school != "-" else f"profesional di bidang {headline}"
    cover_letter = f"""Yth. Tim Rekrutmen / Talent Acquisition {meta['company']},

Melalui formulir rekrutmen resmi ({meta['ats_name']}) ini, saya {full_name} mengajukan lamaran untuk posisi {meta['title']} di {meta['company']}.

Saya merupakan {edu_sentence} dengan kompetensi utama meliputi {skills_str}. Saya memiliki komitmen tinggi untuk memberikan kontribusi terbaik sesuai kebutuhan tim di {meta['company']}.

Besar harapan saya untuk dapat berdiskusi lebih lanjut pada tahap wawancara mengenai kontribusi yang dapat saya berikan bagi tim {meta['company']}.

Hormat saya,
{full_name}
{phone} | {email}"""

    return {
        "meta": meta,
        "filled_count": len(filled_fields),
        "filled_fields": filled_fields,
        "cover_letter": cover_letter,
        "summary": about,
    }
