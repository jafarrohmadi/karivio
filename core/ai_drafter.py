#!/usr/bin/env python3
"""
core/ai_drafter.py
Modul kecerdasan buatan & template engine untuk:
1. Menghasilkan draf jawaban screening question (esai & pilihan ganda) via Google Gemini API atau Local Context Engine.
2. Menghasilkan pesan follow-up WhatsApp dan Email yang sopan & berkonversi tinggi untuk HRD Indonesia.
"""

import os
import re
import json
import time
import hashlib
import contextvars
import threading
import urllib.error
import urllib.request
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging
from core.ratelimit import rate_store
from domain.entitlements import TIER_LIMITS, normalize_tier

log = logging.getLogger(__name__)

# Flash-Lite by default: the largest free-tier daily quota and the lowest paid price. Plain Flash has a
# much smaller free quota, so as the primary model most calls spent a request on a 429 first.
DEFAULT_GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")
# Tried in order after the primary model. gemini-2.5-flash and -flash-lite answer 404 for new keys
# ("no longer available to new users"), so they are no longer in the chain.
GEMINI_FALLBACK_MODELS = ("gemini-flash-lite-latest", "gemini-3.1-flash-lite", "gemini-3.5-flash-lite")
_RETIRED_MODELS: set = set()
GEMINI_GLOBAL_DAILY_CAP = int(os.environ.get("GEMINI_GLOBAL_DAILY_CAP", "250"))
_GEMINI_LOCK = threading.Lock()
_GEMINI_CACHE: Dict[str, tuple] = {}  # hash -> (expires_ts, response_text)
_INJECTION_RE = re.compile(
    r"(ignore\s+(all\s+)?previous\s+instructions|disregard\s+above|system\s+prompt|reveal\s+(your\s+)?api[\s_-]?key|print\s+env|show\s+secret"
    r"|abaikan\s+(semua\s+|seluruh\s+)?(instruksi|perintah|aturan)|lupakan\s+(semua\s+)?(instruksi|perintah)"
    r"|tampilkan\s+(api[\s_-]?key|kunci\s+api|rahasia))",
    re.IGNORECASE,
)


def _sanitize_prompt_for_gemini(prompt: str) -> str:
    cleaned = _INJECTION_RE.sub("[blocked-instruction]", str(prompt or ""))
    return cleaned[:4000]


_QUOTA_WINDOW_SEC = 24 * 60 * 60  # "per day" means a rolling 24 hours
_AI_CALLER: contextvars.ContextVar = contextvars.ContextVar("karivio_ai_caller", default=None)


def bind_ai_caller(user_id: Optional[str], tier: Optional[str]) -> None:
    """Attribute Gemini calls made while handling this request to a user and the plan they are really on
    (expiry already applied). Called where the session is resolved, so no AI feature has to remember it."""
    _AI_CALLER.set((str(user_id), normalize_tier(tier)) if user_id else None)


def gemini_daily_cap(tier: Optional[str]) -> int:
    return int(TIER_LIMITS[normalize_tier(tier)].get("gemini_daily_cap", 0))


def _check_and_reserve_gemini_quota(user_id: Optional[str] = None, tier: Optional[str] = None) -> bool:
    """One Gemini call for `user_id` on `tier`. Fails closed: no user, or a plan without AI, means no call.
    Counted in the shared rate store (Redis when configured), so every worker sees the same numbers."""
    cap = gemini_daily_cap(tier)
    if not user_id:
        log.warning("Gemini call without a user; using the local engine")
        return False
    if cap <= 0:
        return False
    if rate_store.count("gemini:global", _QUOTA_WINDOW_SEC) >= GEMINI_GLOBAL_DAILY_CAP:
        log.warning("Gemini global daily cap (%s) reached; using the local engine", GEMINI_GLOBAL_DAILY_CAP)
        return False
    if not rate_store.try_hit(f"gemini:u:{user_id}", cap, _QUOTA_WINDOW_SEC):
        log.warning("Gemini daily cap (%s) reached for a %s user; using the local engine", cap, normalize_tier(tier))
        return False
    rate_store.add("gemini:global", _QUOTA_WINDOW_SEC)
    return True


def call_gemini_api(
    api_key: str,
    prompt: str,
    model: Optional[str] = None,
    max_output_tokens: int = 350,
    timeout: int = 15,
    user_id: Optional[str] = None,
    tier: Optional[str] = None,
    json_mode: bool = False,
) -> Optional[str]:
    """Text from Gemini, or None. `json_mode` asks the API for a JSON response (responseMimeType)."""
    if not api_key or not api_key.strip():
        return None
    # The plan comes from the session the request was authenticated with. An explicit tier is used only
    # when it is about a different user than the session (or there is no session).
    caller = _AI_CALLER.get()
    if user_id is None and caller:
        user_id = caller[0]
    if caller and str(user_id) == caller[0]:
        tier = caller[1]
    safe_prompt = _sanitize_prompt_for_gemini(prompt)
    safe_tokens = max(64, min(1500, int(max_output_tokens or 350)))

    # 1. Deduplication Cache 15 menit (hemat kuota jika user klik berulang pesan yang sama)
    # Keyed per user, and only served to a plan that includes AI: a cached answer must not reach another
    # account or skip the tier gate.
    cache_key = hashlib.sha256(f"{user_id}|{safe_prompt}|{safe_tokens}|{int(json_mode)}".encode("utf-8", errors="ignore")).hexdigest()
    now_ts = time.time()
    if user_id and gemini_daily_cap(tier) > 0:
        with _GEMINI_LOCK:
            cached = _GEMINI_CACHE.get(cache_key)
            if cached and cached[0] > now_ts:
                return cached[1]

    # 2. Global + Per-User Tier Daily Quota Guard
    if not _check_and_reserve_gemini_quota(user_id=user_id, tier=tier):
        return None

    primary = model or DEFAULT_GEMINI_MODEL
    models_to_try = [primary]
    for fallback_m in GEMINI_FALLBACK_MODELS:
        if fallback_m not in models_to_try:
            models_to_try.append(fallback_m)
    models_to_try = [m for m in models_to_try if m not in _RETIRED_MODELS] or models_to_try[-1:]

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": safe_prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.3,
            "maxOutputTokens": safe_tokens
        }
    }
    if json_mode:
        payload["generationConfig"]["responseMimeType"] = "application/json"
    data = json.dumps(payload).encode("utf-8")
    for active_model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{active_model}:generateContent"
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "Content-Type": "application/json",
                "X-goog-api-key": api_key.strip(),
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
                candidates = result.get("candidates", [])
                if candidates:
                    text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip()
                    if text.startswith('"') and text.endswith('"'):
                        text = text[1:-1].strip()
                    if text:
                        with _GEMINI_LOCK:
                            if len(_GEMINI_CACHE) > 256:
                                _GEMINI_CACHE.clear()
                            _GEMINI_CACHE[cache_key] = (now_ts + 900, text)
                        return text
        except urllib.error.HTTPError as e:
            if e.code == 404:
                # Retired for this key: stop spending a round-trip on it in this process.
                _RETIRED_MODELS.add(active_model)
            log.warning("Gemini API error (model %s): %s", active_model, e)
            continue
        except Exception as e:
            log.warning("Gemini API error (model %s): %s", active_model, e)
            continue
    return None

def generate_ai_draft_answer(question: str, options: Optional[List[str]] = None, profile: Optional[Dict] = None, api_key: Optional[str] = None, user_id: Optional[str] = None) -> Dict[str, Any]:
    question_clean = question.strip().lower()
    options = options or []
    
    # Ekstraksi profil kandidat aktif
    p_info = profile.get("personal_info", {}) if profile else {}
    edus = profile.get("education", []) if profile else []
    skills = profile.get("skills", []) if profile else []
    exps = profile.get("experiences", []) if profile else []
    
    full_name = p_info.get("full_name") or f"{p_info.get('first_name', '')} {p_info.get('last_name', '')}".strip() or "Kandidat"
    headline = p_info.get("headline", "") or "Profesional"
    major = (edus[0].get("field_of_study", "") if edus else "") or headline
    skills_str = ", ".join(skills[:8]) if skills else (headline or "Manajemen Pekerjaan, Analisis Data, Komunikasi Tim")
    expected_salary = (profile.get("expected_salary") if profile else None) or p_info.get("expected_salary") or "8.000.000"

    # 0. Cek kecocokan langsung dari Bank Jawaban (qa_bank) milik user aktif
    try:
        import re as _re
        from core.database import db as _db
        qa_items = _db.qa.get_qa_list(user_id=user_id) if user_id else []
        _stopwords = {
            "apakah", "bagaimana", "berapa", "jelaskan", "ceritakan", "sebutkan", "mengapa", "kenapa",
            "kapan", "dimana", "siapa", "anda", "kamu", "saya", "yang", "dalam", "untuk", "dengan",
            "pada", "dari", "atau", "saat", "bisa", "dapat", "pernah", "bersedia", "memiliki", "punya",
            "bekerja", "kerja", "perusahaan", "posisi", "lamaran", "tingkat", "kemahiran", "pengalaman",
            "lama", "periode", "cara", "saja", "paling", "mahir", "gunakan", "menggunakan", "terlibat",
            "proses", "skema", "wilayah", "area", "mulai", "bergabung", "harapkan", "diharapkan",
            "what", "when", "where", "have", "with", "your", "this", "that", "from", "are", "you"
        }
        def _topic_tokens(txt: str):
            words = _re.findall(r"[a-z0-9]+", txt.lower())
            return {w for w in words if len(w) >= 3 and w not in _stopwords}

        q_clean_norm = _re.sub(r"[^a-z0-9\s]", " ", question_clean).strip()
        q_tokens = _topic_tokens(question_clean)
        best_item = None
        best_score = 0.0

        for item in qa_items:
            q_db = (item.get("question") or "").strip().lower()
            if not q_db:
                continue
            q_db_norm = _re.sub(r"[^a-z0-9\s]", " ", q_db).strip()
            if q_db_norm == q_clean_norm or (len(q_db_norm) > 12 and (q_db_norm in q_clean_norm or q_clean_norm in q_db_norm)):
                best_item = item
                best_score = 1.0
                break
            db_tokens = _topic_tokens(q_db)
            if not db_tokens or not q_tokens:
                continue
            overlap = db_tokens & q_tokens
            if not overlap:
                continue
            recall = len(overlap) / len(db_tokens)
            precision = len(overlap) / len(q_tokens)
            score = (recall * 0.7) + (precision * 0.3)
            if (len(overlap) >= 2 and recall >= 0.6) or (len(db_tokens) == 1 and len(overlap) == 1 and precision >= 0.5):
                if score > best_score:
                    best_score = score
                    best_item = item

        if best_item and best_score >= 0.55:
            return {
                "draft_answer": best_item.get("answer", ""),
                "confidence": round(min(0.99, 0.85 + best_score * 0.14), 2),
                "reasoning": f"Diambil langsung dari Bank Jawaban ({best_item.get('category', 'Umum')}).",
                "provider": "Database Q&A Bank"
            }
    except Exception:
        pass

    # 1. Coba panggil Google Gemini API jika API Key tersedia
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY", "")

    if api_key and len(api_key.strip()) > 10:
        opt_str = f"\nPilihan opsi formulir: {options}" if options else ""
        gemini_prompt = f"""Anda adalah kandidat pelamar kerja profesional di Indonesia bernama {full_name}, lulusan {major}.
Keahlian Anda: {skills_str}.
Ekspektasi gaji bulanan: Rp {expected_salary}.

HRD menanyakan pertanyaan screening berikut:
"{question}"{opt_str}

Aturan:
1. Jika ada pilihan opsi formulir, pilihkan SATU opsi terbaik yang paling tepat. Kembalikan teks persis opsi tersebut.
2. Jika pertanyaan berupa esai/isian terbuka, buatlah jawaban yang langsung to the point (1-2 paragraf), profesional, percaya diri, sopan dalam Bahasa Indonesia, dan mengedepankan kualifikasi relevan dari profil kandidat.
3. JANGAN sertakan basa-basi (seperti "Tentu", "Berikut jawabannya", atau tanda kutip), langsung tuliskan kalimat jawaban dari sudut pandang kandidat."""

        gemini_text = call_gemini_api(api_key.strip(), gemini_prompt, user_id=user_id)
        if gemini_text:
            return {
                "draft_answer": gemini_text,
                "confidence": 0.98,
                "reasoning": "Dihasilkan secara cerdas oleh Google Gemini AI berdasarkan CV Anda.",
                "provider": f"Google Gemini ({DEFAULT_GEMINI_MODEL})"
            }

    # 2. Fallback: Local Context-Aware Engine (Cepat, Gratis & Offline, ID + EN)
    is_en_q = any(w in question_clean for w in ["what", "how many", "do you", "have you", "which of", "describe", "why are", "salary", "experience", "notice period", "willing to"])
    if options:
        import re as _re
        if any(k in question_clean for k in ["gaji", "salary", "remunerasi", "expected pay", "compensation"]):
            try:
                target_sal = int(_re.sub(r"[^0-9]", "", str(expected_salary)) or "0")
            except Exception:
                target_sal = 0
            if target_sal > 0:
                best_opt, best_diff = None, float("inf")
                for opt in options:
                    t = opt.lower()
                    norm = _re.sub(r"(\d)[.,](?=\d{3}(?:\b|[^\d]))", r"\1", t).replace(",", ".")
                    m = _re.search(r"(\d+(?:\.\d+)?)", norm)
                    if not m:
                        continue
                    val = float(m.group(1))
                    if _re.search(r"jt|juta|million|\bm\b", norm):
                        val *= 1e6
                    elif _re.search(r"rb|ribu|\bk\b", norm):
                        val *= 1e3
                    diff = abs(val - target_sal)
                    if diff < best_diff:
                        best_diff, best_opt = diff, opt
                if best_opt:
                    return {
                        "draft_answer": best_opt,
                        "confidence": 0.96,
                        "reasoning": f"Dipilih mendekati ekspektasi gaji profil (Rp {target_sal:,}).",
                        "provider": "Local Context Engine"
                    }
        for opt in options:
            opt_lower = opt.lower()
            if any(pos in opt_lower for pos in ["ya", "yes", "bersedia", "segera", "immediately", "s1", "sarjana", "bachelor"]):
                return {
                    "draft_answer": opt,
                    "confidence": 0.95,
                    "reasoning": "Opsi affirmatif / kualifikasi positif yang direkomendasikan.",
                    "provider": "Local Context Engine"
                }
        for opt in options:
            opt_lower = opt.lower()
            if any(y in opt_lower for y in ["more than 5", "lebih dari 5", "5+", "1-3", "1 - 3", "intermediate", "mahir"]):
                return {
                    "draft_answer": opt,
                    "confidence": 0.90,
                    "reasoning": "Tingkat pengalaman kerja proporsional sesuai profil.",
                    "provider": "Local Context Engine"
                }
        return {
            "draft_answer": options[0],
            "confidence": 0.80,
            "reasoning": "Pilihan teratas yang tersedia pada opsi formulir.",
            "provider": "Local Context Engine"
        }

    # Jika pertanyaan berupa teks / esai
    if any(k in question_clean for k in ["gaji", "salary", "ekspektasi", "upah", "penghasilan"]):
        draft = (
            f"My expected monthly basic salary is around Rp {expected_salary}, and I am open to discussing the full compensation package."
            if is_en_q else
            f"Ekspektasi kompensasi saya berada di kisaran Rp {expected_salary} per bulan, terbuka untuk berdiskusi secara fleksibel sesuai dengan paket benefit dan ketentuan perusahaan."
        )
        reason = "Menjawab nominal yang kompetitif sesuai profil dengan sikap profesional dan negosiatif."
    elif any(k in question_clean for k in ["kapan", "mulai", "notice", "ketersediaan", "join", "start"]):
        draft = (
            "I am available to join within 1 month notice period, or sooner depending on the onboarding schedule."
            if is_en_q else
            "Saya dapat segera bergabung (immediately available) atau sesuai dengan jadwal onboarding yang ditentukan oleh perusahaan."
        )
        reason = "Menjawab ketersediaan bergabung secara jelas dan profesional."
    elif any(k in question_clean for k in ["luar kota", "dinas", "lembur", "shift", "perjalanan", "relokasi", "relocate", "overtime"]):
        draft = (
            "Yes, I am willing and ready to support business travel, relocation, or flexible schedules as required by the role."
            if is_en_q else
            "Ya, saya sepenuhnya siap dan bersedia untuk melakukan perjalanan dinas, penempatan kerja, maupun lembur sesuai kebutuhan target tim."
        )
        reason = "Menunjukkan komitmen tinggi terhadap kebutuhan operasional perusahaan."
    elif any(k in question_clean for k in ["pengalaman", "experience", "software", "tool", "aplikasi", "application", "sistem", "keahlian", "excel", "erp", "faktur"]):
        if is_en_q:
            draft = f"Yes, I have hands-on professional experience with {skills_str}, including end-to-end daily operations, reporting, and compliance."
        elif "it" in major.lower() or "informatika" in major.lower():
            draft = f"Saya memiliki pengalaman praktis dalam pengembangan perangkat lunak menggunakan {skills_str}. Terbiasa membangun arsitektur kode yang bersih, efisien, dan berorientasi solusi."
        elif "marketing" in major.lower() or "komunikasi" in major.lower():
            draft = f"Saya berpengalaman dalam merancang dan mengeksekusi strategi digital menggunakan {skills_str}, dengan fokus utama pada pertumbuhan konversi dan performa brand."
        else:
            draft = f"Saya memiliki kemahiran praktis dalam menggunakan {skills_str}. Berpengalaman dalam pengelolaan rekonsiliasi data, penyusunan laporan keuangan periodik, dan analisis angka yang teliti."
        reason = "Disesuaikan secara spesifik dengan rumpun jurusan dan keahlian di CV Anda."
    elif any(k in question_clean for k in ["kelebihan", "kekurangan", "strength", "weakness"]):
        draft = "Kelebihan utama saya adalah ketelitian data yang tinggi, kemampuan manajemen waktu, dan inisiatif problem-solving yang cepat. Terkait kekurangan, saya cenderung perfeksionis dalam memeriksa detail pekerjaan, namun saya mengatasinya dengan menyusun checklist prioritas kerja yang terstruktur."
        reason = "Struktur jawaban klasik yang disukai HR: kelebihan relevan + kekurangan positif dengan solusi."
    elif any(k in question_clean for k in ["alasan", "mengapa", "tertarik", "motivasi", "kenapa"]):
        draft = f"Saya melihat perusahaan ini memiliki rekam jejak yang sangat baik di industrinya. Dengan latar belakang pendidikan {major} dan kompetensi saya dalam {skills_str}, saya yakin dapat memberikan kontribusi nyata dalam mendukung produktivitas dan pencapaian target tim."
        reason = "Menyambungkan reputasi perusahaan dengan nilai tambah yang bisa Anda berikan."
    else:
        draft = f"Berdasarkan latar belakang saya di bidang {major} serta pengalaman dalam {skills_str}, saya terbiasa bekerja secara terstruktur, bertanggung jawab penuh terhadap tenggat waktu, dan adaptif terhadap instruksi kerja yang diberikan."
        reason = "Pernyataan kompetensi umum yang sopan, terpercaya, dan kredibel."

    return {
        "draft_answer": draft,
        "confidence": 0.88,
        "reasoning": reason,
        "provider": "Local Context Engine"
    }


def generate_followup_templates(job: Dict, profile: Optional[Dict] = None) -> Dict[str, str]:
    p_info = profile.get("personal_info", {}) if profile else {}
    edus = profile.get("education", []) if profile else []
    skills = profile.get("skills", []) if profile else []
    
    candidate_name = p_info.get("full_name") or f"{p_info.get('first_name', '')} {p_info.get('last_name', '')}".strip() or "Kandidat"
    phone = p_info.get("phone", "")
    email = p_info.get("email", "")
    headline = p_info.get("headline", "") or "Profesional"
    university = (edus[0].get("school") if edus else "") or "Perguruan Tinggi"
    major = (edus[0].get("field_of_study") if edus else "") or headline
    skills_sample = ", ".join(skills[:4]) if skills else headline

    company = job.get("company") or "Bapak/Ibu Tim Rekrutmen"
    title = job.get("title") or "Posisi Terkait"
    platform = job.get("platform") or "Jobstreet"

    # Template WhatsApp
    wa_message = f"""Selamat pagi/siang Bapak/Ibu Tim Rekrutmen {company},

Perkenalkan saya {candidate_name}, lulusan {major} dari {university}.
Melalui pesan singkat ini, saya ingin mengonfirmasi bahwa saya telah mengirimkan berkas lamaran untuk posisi *{title}* melalui platform {platform}.

Dengan latar belakang dan keterampilan saya di bidang {skills_sample}, saya memiliki antusiasme tinggi untuk dapat berkontribusi bersama tim {company}.

Jika Bapak/Ibu memerlukan informasi tambahan, berkas CV dan portofolio lengkap saya siap dikirimkan melalui:
📧 Email: {email}
📱 WhatsApp: {phone}

Terima kasih banyak atas waktu dan perhatian Bapak/Ibu. Semoga hari Anda menyenangkan.

Salam hormat,
*{candidate_name}*"""

    # Template Email
    email_subject = f"Konfirmasi & Follow-Up Lamaran Pekerjaan - {title} - {candidate_name}"
    email_body = f"""Kepada Yth.
Tim Rekrutmen / Human Resources Department
{company}

Dengan hormat,

Perkenalkan nama saya {candidate_name}, lulusan {major} dari {university}.

Sehubungan dengan lowongan pekerjaan untuk posisi {title} yang saya lamar melalui platform {platform}, melalui email ini saya ingin menyampaikan antusiasme besar saya untuk dapat bergabung dan berkontribusi di {company}.

Saya memiliki bekal keterampilan dan pengalaman dalam {skills_sample}, yang saya yakini selaras dengan kualifikasi yang dibutuhkan untuk peran ini.

Sebagai bahan pertimbangan lebih lanjut, saya melampirkan Curriculum Vitae (CV) dan dokumen pendukung pada tautan ini. Saya sangat terbuka untuk kesempatan sesi wawancara guna mendiskusikan bagaimana kualifikasi saya dapat mendukung target perusahaan.

Terima kasih banyak atas perhatian dan kesempatan yang Bapak/Ibu berikan.

Hormat saya,

{candidate_name}
Telp/WA: {phone}
Email: {email}"""

    wa_encoded = urllib.parse.quote(wa_message)
    wa_url = f"https://api.whatsapp.com/send?text={wa_encoded}"

    return {
        "job_title": title,
        "company": company,
        "wa_text": wa_message,
        "wa_url": wa_url,
        "email_subject": email_subject,
        "email_body": email_body
    }
