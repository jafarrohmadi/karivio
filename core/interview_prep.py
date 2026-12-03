#!/usr/bin/env python3
"""
core/interview_prep.py
AI Interview Prep per Lowongan (Metode STAR) + Evaluator Jawaban Latihan.
Menggunakan Google Gemini (gemini-2.5-flash) dengan automatic fallback ke Local STAR Engine
yang dipersonalisasi dari profil & pengalaman nyata kandidat.
"""

import json
import re
from typing import Any, Dict, Optional

from core.cv_tailor import _get_personal, extract_jd_keywords
import logging

log = logging.getLogger(__name__)


def _extract_json_block(raw: str) -> Optional[Dict[str, Any]]:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    try:
        obj = json.loads(cleaned[start : end + 1])
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def _pick_role_track(role: str, jd: str) -> str:
    text = f"{role} {jd}".lower()
    if any(k in text for k in ["account", "akuntan", "finance", "keuangan", "tax", "pajak", "audit", "treasury", "billing", "payroll"]):
        return "finance"
    if any(k in text for k in ["software", "developer", "engineer", "backend", "frontend", "fullstack", "data", "devops", "qa", "it ", "programmer"]):
        return "tech"
    if any(k in text for k in ["marketing", "sales", "business development", "bd", "seo", "social media", "brand", "growth", "account executive"]):
        return "growth"
    if any(k in text for k in ["hr", "human resource", "recruit", "people", "admin", "ga ", "general affair", "operasional", "operations"]):
        return "ops_hr"
    return "general"


def _build_local_questions(
    profile: Dict[str, Any],
    role: str,
    company: str,
    job_description: str,
    interview_stage: str,
) -> Dict[str, Any]:
    p = _get_personal(profile)
    exps = profile.get("experiences") or []
    skills = [s.strip() for s in (profile.get("skills") or []) if isinstance(s, str) and s.strip()]
    edus = profile.get("education") or []

    full_name = p.get("full_name") or "Saya"
    headline = p.get("headline") or role or "Profesional"
    from domain.bot import parse_salary_int
    _sal = parse_salary_int(profile.get("expected_salary") or p.get("expected_salary"))
    salary_phrase = (f"di kisaran Rp {_sal:,}".replace(",", ".") + " per bulan") if _sal >= 500_000 else "sesuai standar pasar dan tanggung jawab posisi"
    target_role = (role or headline or "posisi ini").strip()
    target_comp = (company or "perusahaan Anda").strip()

    latest_exp = exps[0] if exps else {}
    latest_title = latest_exp.get("title") or headline
    latest_comp = latest_exp.get("company") or "perusahaan sebelumnya"
    latest_desc = (latest_exp.get("description") or "").strip()
    latest_bullets = [ln.strip("•-* \t") for ln in re.split(r"[\n;]+", latest_desc) if ln.strip("•-* \t")]
    main_achievement = (
        latest_bullets[0]
        if latest_bullets
        else f"mengelola operasional harian {latest_title} dengan akurasi tinggi dan ketepatan deadline"
    )
    second_achievement = (
        latest_bullets[1]
        if len(latest_bullets) > 1
        else f"berkoordinasi lintas divisi untuk memastikan pelaporan dan target tim tercapai tepat waktu"
    )

    major = (edus[0].get("field_of_study") or edus[0].get("degree") or "") if edus else ""
    school = (edus[0].get("school") or "") if edus else ""
    edu_phrase = f" dengan latar belakang pendidikan {major}" + (f" dari {school}" if school else "") if major else ""

    jd_keywords = extract_jd_keywords(job_description, target_role) if job_description.strip() else []
    top_skills = ", ".join((jd_keywords[:4] or skills[:4] or ["manajemen waktu", "analisis data", "komunikasi tim"]))
    track = _pick_role_track(target_role, job_description)

    # Track-specific technical questions
    if track == "finance":
        tech_q1 = f"Bagaimana alur Anda memastikan akurasi saat melakukan rekonsiliasi data keuangan dan closing bulanan untuk peran {target_role}?"
        tech_a1 = (
            f"Di {latest_comp}, saya selalu menerapkan checklist bertahap sebelum closing: pertama memverifikasi kelengkapan dokumen sumber dan bukti transaksi, "
            f"kedua mencocokkan mutasi bank/ledger secara berkala mingguan agar selisih langsung terdeteksi lebih awal, dan ketiga melakukan cross-check memakai formula Excel/sistem ERP. "
            f"Dengan disiplin tersebut, proses pelaporan selalu selesai tepat waktu tanpa revisi berulang."
        )
        tech_q2 = f"Jika ditemukan selisih pencatatan atau keterlambatan dokumen dari divisi lain menjelang deadline laporan di {target_comp}, langkah apa yang Anda ambil?"
        tech_a2 = (
            f"Saya akan langsung melacak sumber selisih berdasarkan nilai materialitas terbesar terlebih dahulu, lalu menghubungi PIC divisi terkait secara proaktif dengan daftar dokumen yang spesifik. "
            f"Jika dokumen fisik belum tersedia saat cut-off, saya mencatat accrual sesuai standar akuntansi yang berlaku dan melampirkan catatan transparan ke atasan agar integritas laporan tetap terjaga."
        )
    elif track == "tech":
        tech_q1 = f"Ceritakan arsitektur atau fitur paling menantang yang pernah Anda bangun dan relevansinya dengan kebutuhan {target_role} di {target_comp}."
        tech_a1 = (
            f"Saat menjabat sebagai {latest_title} di {latest_comp}, saya menangani {main_achievement}. "
            f"Saya memecah masalah menjadi modul kecil yang teruji, memastikan observabilitas serta performa query/API tetap stabil, dan melakukan code review rutin. "
            f"Pendekatan terstruktur ini bisa langsung saya bawa untuk mendukung skalabilitas tim di {target_comp}."
        )
        tech_q2 = f"Bagaimana pendekatan Anda melakukan debugging saat ada bug kritis di production menjelang rilis?"
        tech_a2 = (
            f"Saya mulai dengan mereproduksi masalah secara terisolasi, membaca log/trace untuk menemukan root cause (bukan sekadar menambal gejala), "
            f"menyiapkan rollback/hotfix yang aman, lalu menambahkan automated test dan catatan post-mortem agar insiden serupa tidak terulang."
        )
    elif track == "growth":
        tech_q1 = f"Bagaimana cara Anda mengukur keberhasilan kampanye atau pipeline untuk peran {target_role} dan mengoptimalkan KPI yang meleset?"
        tech_a1 = (
            f"Saya selalu memetakan funnel dari awareness hingga konversi dan memantau metrik kunci secara mingguan. "
            f"Ketika performa turun, saya melakukan A/B testing pada pesan/channel, menganalisis segmen dengan ROI tertinggi, lalu mengalokasikan fokus ke aktivitas yang paling berdampak pada target bisnis."
        )
        tech_q2 = f"Jika target kuartalan di {target_comp} terasa sangat agresif, strategi 30-60-90 hari apa yang akan Anda jalankan?"
        tech_a2 = (
            f"30 hari pertama saya fokus memahami produk, data historis, dan bottleneck utama. Hari ke-31 sampai 60 saya eksekusi quick wins pada channel paling potensial, "
            f"dan hari ke-61 sampai 90 saya skalakan strategi yang terbukti efektif sambil menyusun laporan evaluasi terukur."
        )
    else:
        tech_q1 = f"Keahlian utama apa yang menurut Anda paling menentukan keberhasilan seorang {target_role}, dan bagaimana Anda menerapkannya?"
        tech_a1 = (
            f"Menurut saya kombinasi ketelitian eksekusi, prioritas kerja, dan penguasaan {top_skills}. "
            f"Di {latest_comp}, saya menerapkan hal ini saat {main_achievement}, sehingga pekerjaan tetap terukur dan minim kesalahan meskipun beban kerja sedang tinggi."
        )
        tech_q2 = f"Bagaimana cara Anda menangani beberapa pekerjaan prioritas tinggi yang deadline-nya bersamaan di {target_comp}?"
        tech_a2 = (
            f"Saya mengelompokkan tugas berdasarkan urgensi dan dampaknya, menyusun timeline realistis, lalu menyelaraskan ekspektasi dengan atasan sejak awal. "
            f"Saya juga memanfaatkan template/checklist kerja agar proses repetitif bisa dieksekusi jauh lebih cepat tanpa mengorbankan kualitas."
        )

    questions = [
        {
            "id": "q1",
            "category": "Perkenalan",
            "difficulty": "Mudah",
            "question": f"Bisa perkenalkan diri Anda secara singkat dan ceritakan mengapa Anda tertarik melamar sebagai {target_role} di {target_comp}?",
            "what_hr_looks_for": "Kejelasan komunikasi, relevansi pengalaman (Present-Past-Future), dan apakah Anda benar-benar memahami posisi yang dilamar.",
            "star": {
                "situation": f"Saat ini saya berfokus di bidang {latest_title}{edu_phrase}.",
                "task": f"Terbiasa menangani {main_achievement}.",
                "action": f"Mengasah keahlian inti pada {top_skills} untuk menjaga standar kualitas dan ketepatan waktu.",
                "result": f"Siap membawa pengalaman tersebut untuk berkontribusi langsung sebagai {target_role} di {target_comp}."
            },
            "sample_answer": (
                f"Halo, nama saya {full_name}. Saya adalah profesional di bidang {latest_title}{edu_phrase}. "
                f"Pada pengalaman terakhir saya di {latest_comp}, saya bertanggung jawab untuk {main_achievement} serta {second_achievement}. "
                f"Saya tertarik bergabung sebagai {target_role} di {target_comp} karena ruang lingkup pekerjaannya sangat selaras dengan keahlian saya di {top_skills}, "
                f"dan saya ingin memberikan kontribusi nyata bagi target tim di sini."
            ),
            "tips": [
                "Jaga durasi jawaban 60–90 detik dengan alur: Profil sekarang → Pencapaian kunci → Alasan melamar.",
                "Hindari membaca ulang seluruh isi CV dari SD sampai kuliah; fokus pada 2 tahun terakhir."
            ],
        },
        {
            "id": "q2",
            "category": "STAR Behavioral",
            "difficulty": "Menengah",
            "question": f"Ceritakan satu pencapaian kerja yang paling Anda banggakan dan relevan dengan posisi {target_role}.",
            "what_hr_looks_for": "Bukti nyata dampak kerja (angka/efisiensi/akurasi), inisiatif pribadi, dan struktur cerita STAR yang runtut.",
            "star": {
                "situation": f"Saat bekerja sebagai {latest_title} di {latest_comp}, tim menghadapi tuntutan ketepatan data dan jadwal pelaporan yang ketat.",
                "task": f"Saya diberi tanggung jawab utama untuk memastikan {main_achievement} berjalan akurat tanpa keterlambatan.",
                "action": f"Saya menyusun alur verifikasi sistematis dan memanfaatkan {top_skills} untuk mempercepat pengecekan rutin serta berkoordinasi aktif dengan tim terkait.",
                "result": "Hasilnya, pekerjaan selesai konsisten sebelum deadline dengan tingkat akurasi tinggi dan mendapat apresiasi positif dari atasan."
            },
            "sample_answer": (
                f"Ketika bertugas sebagai {latest_title} di {latest_comp}, kami menghadapi volume pekerjaan tinggi dengan tenggat waktu ketat. "
                f"Tugas saya adalah memastikan {main_achievement} selesai akurat. "
                f"Untuk mengatasinya, saya merapikan alur pengecekan bertahap menggunakan {top_skills} dan rutin melakukan sinkronisasi dengan tim terkait sebelum batas waktu. "
                f"Hasilnya, seluruh laporan dan target operasional terselesaikan tepat waktu dengan revisi yang sangat minim."
            ),
            "tips": [
                "Tambahkan angka konkret dari pengalaman nyata Anda (mis. mengurangi error 30% atau mempercepat proses 2 hari).",
                "Gunakan kata 'Saya' saat menjelaskan kontribusi pribadi di bagian Action, bukan hanya 'Kami'."
            ],
        },
        {
            "id": "q3",
            "category": "STAR Behavioral",
            "difficulty": "Menengah",
            "question": "Pernahkah Anda menghadapi tekanan deadline ketat atau kendala tak terduga di pekerjaan? Bagaimana cara Anda menyelesaikannya?",
            "what_hr_looks_for": "Ketahanan mental (resilience), kemampuan problem-solving terstruktur, dan komunikasi proaktif di bawah tekanan.",
            "star": {
                "situation": f"Di {latest_comp}, sempat terjadi perubahan jadwal/kebutuhan data mendadak menjelang tenggat waktu penting.",
                "task": "Saya harus memastikan output tetap lengkap dan akurat tanpa mengganggu alur kerja divisi lain.",
                "action": "Saya segera memetakan item prioritas utama, mengomunikasikan estimasi waktu secara transparan ke atasan, dan fokus mengeksekusi langkah paling krusial lebih dulu.",
                "result": "Pekerjaan berhasil diselesaikan tepat waktu dan kami menambahkan checklist pencegahan agar situasi serupa lebih mudah ditangani ke depannya."
            },
            "sample_answer": (
                f"Pernah, saat di {latest_comp} ada kebutuhan revisi data mendadak beberapa jam sebelum batas akhir. "
                f"Alih-alih panik, saya langsung mengidentifikasi bagian yang paling berdampak, mengomunikasikan rencana pengerjaan ke atasan, lalu menyelesaikannya secara berurutan dengan tetap melakukan double-check. "
                f"Hasilnya, dokumen terkirim tepat waktu tanpa kesalahan dan menjadi standar penanganan cepat di tim kami."
            ),
            "tips": [
                "Tunjukkan ketenangan dan metode kerja, jangan menyalahkan rekan kerja atau perusahaan lama.",
                "Tutup cerita dengan pelajaran atau perbaikan sistem yang Anda terapkan setelahnya."
            ],
        },
        {
            "id": "q4",
            "category": "STAR Behavioral",
            "difficulty": "Kritis",
            "question": "Ceritakan situasi ketika Anda harus bekerja sama dengan rekan atau divisi yang berbeda pendapat. Bagaimana Anda menyikapinya?",
            "what_hr_looks_for": "Kedewasaan emosional, kolaborasi lintas fungsi, dan kemampuan berargumen berbasis data.",
            "star": {
                "situation": f"Saat menjalankan tugas di {latest_comp}, sempat terjadi perbedaan prioritas antara kebutuhan tim saya dan divisi lain.",
                "task": f"Saya perlu menyelaraskan proses agar {second_achievement} tetap berjalan mulus tanpa menimbulkan friksi.",
                "action": "Saya mendengarkan kendala dari sisi mereka terlebih dahulu, memaparkan data dampak terhadap target bersama, lalu mengusulkan jadwal serta format kerja yang saling memudahkan.",
                "result": "Kedua tim mencapai kesepakatan, komunikasi menjadi jauh lebih lancar, dan target bersama tercapai sesuai jadwal."
            },
            "sample_answer": (
                f"Di {latest_comp}, saya pernah berbeda pandangan soal alur pengiriman data dengan divisi lain. "
                f"Saya mengajak berdiskusi singkat untuk memahami kendala beban kerja mereka, lalu menunjukkan data bagaimana keterlambatan berdampak ke target bersama. "
                f"Akhirnya kami menyepakati format ringkas dan jadwal cut-off yang realistis sehingga kedua pihak terbantu dan kolaborasi berjalan jauh lebih efektif."
            ),
            "tips": [
                "Tekankan empati + data objektif, bukan siapa yang menang atau kalah.",
                "Hindari membicarakan konflik personal; fokus pada solusi proses kerja."
            ],
        },
        {
            "id": "q5",
            "category": "Teknis",
            "difficulty": "Kritis",
            "question": tech_q1,
            "what_hr_looks_for": f"Penguasaan praktik nyata dan kedalaman teknis untuk peran {target_role}.",
            "star": {
                "situation": f"Kebutuhan standar kualitas dan kecepatan pada fungsi {target_role}.",
                "task": f"Menjaga hasil kerja konsisten sesuai SOP dan KPI {target_comp}.",
                "action": f"Menerapkan alur kerja terstruktur berbasis {top_skills} serta verifikasi berlapis.",
                "result": "Output konsisten, terukur, dan siap diaudit atau digunakan langsung oleh pemangku kepentingan."
            },
            "sample_answer": tech_a1,
            "tips": [
                f"Sebutkan tools atau standar konkret yang relevan dengan {target_role} ({top_skills}).",
                "Jelaskan langkah kerja secara runtut (1-2-3) agar user interviewer mudah mengikuti logika Anda."
            ],
        },
        {
            "id": "q6",
            "category": "Teknis",
            "difficulty": "Menengah",
            "question": tech_q2,
            "what_hr_looks_for": "Cara berpikir sistematis saat menghadapi edge-case atau hambatan operasional di lapangan.",
            "star": {
                "situation": "Hambatan operasional mendadak yang berpotensi mengganggu target tim.",
                "task": "Menyelesaikan masalah secara cepat tanpa mengorbankan akurasi dan kepatuhan proses.",
                "action": "Identifikasi akar masalah, eskalasi terukur jika diperlukan, dan dokumentasi solusi.",
                "result": "Risiko terkendali dan tim tetap dapat mengambil keputusan dengan informasi yang jelas."
            },
            "sample_answer": tech_a2,
            "tips": [
                "Tunjukkan bahwa Anda proaktif mencari solusi, bukan menunggu instruksi pasif.",
                "Sertakan contoh konkret jika pernah mengalami skenario serupa."
            ],
        },
        {
            "id": "q7",
            "category": "Perkenalan",
            "difficulty": "Menengah",
            "question": "Apa kelemahan terbesar Anda dan bagaimana Anda mengelolanya di lingkungan kerja?",
            "what_hr_looks_for": "Kejujuran, kesadaran diri (self-awareness), dan bukti nyata bahwa Anda aktif memperbaiki diri.",
            "star": {
                "situation": "Sebelumnya saya cenderung terlalu detail saat memeriksa pekerjaan sehingga memakan waktu lebih lama pada tugas minor.",
                "task": "Saya perlu menjaga ketelitian tanpa mengorbankan kecepatan penyelesaian pekerjaan prioritas.",
                "action": "Saya mulai menerapkan metode time-boxing dan checklist prioritas agar fokus ketelitian diarahkan ke item berdampak tinggi.",
                "result": "Sekarang saya bisa menjaga kualitas kerja tetap akurat sekaligus menyelesaikan tugas lebih efisien."
            },
            "sample_answer": (
                "Salah satu hal yang terus saya kelola adalah kecenderungan menghabiskan waktu terlalu lama untuk mengecek detail minor. "
                "Untuk mengatasinya, sekarang saya menggunakan checklist prioritas dan time-boxing sehingga ketelitian maksimal tetap terjaga pada hal-hal krusial, "
                "sementara ritme kerja keseluruhan tetap cepat dan sesuai deadline."
            ),
            "tips": [
                "Hindari jawaban klise seperti 'Saya terlalu perfeksionis' tanpa bukti perbaikan nyata.",
                "Pilih kelemahan yang nyata tapi bukan deal-breaker fatal bagi posisi ini."
            ],
        },
        {
            "id": "q8",
            "category": "Negosiasi & Closing",
            "difficulty": "Kritis",
            "question": f"Berapa ekspektasi gaji Anda untuk posisi {target_role} di {target_comp}, dan kapan Anda bisa mulai bergabung?",
            "what_hr_looks_for": "Kesesuaian budget perusahaan, riset pasar, fleksibilitas profesional, dan kesiapan bergabung.",
            "star": {
                "situation": f"Berdasarkan pengalaman di {latest_title} dan ruang lingkup tanggung jawab {target_role}.",
                "task": "Menyampaikan ekspektasi secara profesional tanpa menutup ruang negosiasi.",
                "action": "Menyebutkan kisaran yang wajar disertai keterbukaan terhadap total paket kompensasi.",
                "result": "Diskusi kompensasi tetap positif dan selaras dengan struktur perusahaan."
            },
            "sample_answer": (
                f"Berdasarkan pengalaman saya sebelumnya serta tanggung jawab untuk posisi {target_role}, ekspektasi gaji saya {salary_phrase}. "
                f"Namun saya sangat terbuka untuk berdiskusi lebih lanjut menyesuaikan struktur kompensasi dan benefit keseluruhan di {target_comp}. "
                f"Untuk waktu bergabung, saya siap menyesuaikan prosedur notice period atau mulai sesuai jadwal yang dibutuhkan tim."
            ),
            "tips": [
                "Berikan kisaran (range) yang realistis dan pastikan Anda tahu apakah angka tersebut Gross atau Net.",
                "Tunjukkan antusiasme pada peran & kontribusi, bukan semata nominal."
            ],
        },
    ]

    questions_to_ask_hr = [
        f"Apa target atau prioritas utama yang diharapkan bisa dicapai oleh {target_role} dalam 90 hari pertama di {target_comp}?",
        "Bagaimana struktur tim dan gaya kolaborasi sehari-hari pada divisi ini?",
        "Bagaimana tahapan proses seleksi selanjutnya dan perkiraan linimasanya?"
    ]

    return {
        "role": target_role,
        "company": target_comp,
        "interview_stage": interview_stage or "HR & User",
        "candidate_name": full_name,
        "questions": questions,
        "questions_to_ask_hr": questions_to_ask_hr,
        "ai_engine": "local-star-engine",
    }


def _enhance_interview_with_gemini(
    api_key: str,
    base_data: Dict[str, Any],
    profile: Dict[str, Any],
    job_description: str,
) -> Dict[str, Any]:
    if not api_key:
        return base_data
    try:
        from core.ai_drafter import call_gemini_api

        p = _get_personal(profile)
        exps = (profile.get("experiences") or [])[:3]
        exp_brief = [
            {
                "title": e.get("title", ""),
                "company": e.get("company", ""),
                "description": (e.get("description") or "")[:280],
            }
            for e in exps
        ]
        skills = (profile.get("skills") or [])[:12]

        prompt = (
            "Kamu adalah Career Coach & HR Interviewer Senior Indonesia.\n"
            f"Buatkan 8 pertanyaan interview paling relevan untuk kandidat melamar posisi '{base_data['role']}' "
            f"di perusahaan '{base_data['company']}' (tahap: {base_data['interview_stage']}).\n"
            f"Profil Kandidat: Nama={p.get('full_name','')}, Headline={p.get('headline','')}, Skills={skills}\n"
            f"Pengalaman Kandidat: {json.dumps(exp_brief, ensure_ascii=False)}\n"
            f"Job Description: {(job_description or '')[:1400]}\n\n"
            "PENTING: Jangan mengarang pengalaman palsu. Gunakan pengalaman & skill nyata kandidat di atas untuk mengisi contoh jawaban STAR.\n"
            "Kembalikan HANYA JSON valid tanpa markdown dengan struktur persis:\n"
            "{\n"
            '  "questions": [\n'
            "    {\n"
            '      "id": "q1",\n'
            '      "category": "Perkenalan" | "STAR Behavioral" | "Teknis" | "Negosiasi & Closing",\n'
            '      "difficulty": "Mudah" | "Menengah" | "Kritis",\n'
            '      "question": "pertanyaan dalam Bahasa Indonesia profesional",\n'
            '      "what_hr_looks_for": "1 kalimat apa yang dinilai HRD/User",\n'
            '      "star": {"situation": "...", "task": "...", "action": "...", "result": "..."},\n'
            '      "sample_answer": "contoh jawaban natural siap ucap (3-4 kalimat)",\n'
            '      "tips": ["tip 1", "tip 2"]\n'
            "    }\n"
            "  ],\n"
            '  "questions_to_ask_hr": ["pertanyaan balik 1", "pertanyaan balik 2", "pertanyaan balik 3"]\n'
            "}\n"
            "Pastikan ada tepat 8 pertanyaan (minimal 3 bertipe STAR Behavioral dan 2 bertipe Teknis)."
        )

        raw = call_gemini_api(api_key, prompt, max_output_tokens=2600, timeout=25)
        parsed = _extract_json_block(raw or "")
        if parsed and isinstance(parsed.get("questions"), list) and len(parsed["questions"]) >= 5:
            clean_qs = []
            for idx, q in enumerate(parsed["questions"][:10], start=1):
                if not isinstance(q, dict) or not q.get("question"):
                    continue
                star_raw = q.get("star") if isinstance(q.get("star"), dict) else {}
                clean_qs.append({
                    "id": q.get("id") or f"q{idx}",
                    "category": q.get("category") or "STAR Behavioral",
                    "difficulty": q.get("difficulty") or "Menengah",
                    "question": str(q.get("question", "")).strip(),
                    "what_hr_looks_for": str(q.get("what_hr_looks_for", "")).strip(),
                    "star": {
                        "situation": str(star_raw.get("situation", "")).strip(),
                        "task": str(star_raw.get("task", "")).strip(),
                        "action": str(star_raw.get("action", "")).strip(),
                        "result": str(star_raw.get("result", "")).strip(),
                    },
                    "sample_answer": str(q.get("sample_answer", "")).strip(),
                    "tips": [str(t).strip() for t in (q.get("tips") or [])[:3] if str(t).strip()],
                })
            if len(clean_qs) >= 5:
                out = dict(base_data)
                out["questions"] = clean_qs
                if isinstance(parsed.get("questions_to_ask_hr"), list) and parsed["questions_to_ask_hr"]:
                    out["questions_to_ask_hr"] = [str(x).strip() for x in parsed["questions_to_ask_hr"][:4] if str(x).strip()]
                out["ai_engine"] = "gemini-2.5-flash"
                return out
    except Exception as e:
        log.warning("InterviewPrep Gemini fallback: %s", e)
    return base_data


def generate_interview_prep(
    profile: Dict[str, Any],
    role: str,
    company: str = "",
    job_description: str = "",
    interview_stage: str = "HR & User",
    api_key: str = "",
) -> Dict[str, Any]:
    base_data = _build_local_questions(
        profile=profile or {},
        role=role,
        company=company,
        job_description=job_description,
        interview_stage=interview_stage,
    )
    if api_key:
        return _enhance_interview_with_gemini(api_key, base_data, profile or {}, job_description)
    return base_data


def evaluate_interview_answer(
    question: str,
    user_answer: str,
    role: str = "",
    company: str = "",
    profile: Optional[Dict[str, Any]] = None,
    api_key: str = "",
) -> Dict[str, Any]:
    ans = (user_answer or "").strip()
    words = re.findall(r"\w+", ans)
    word_count = len(words)
    ans_low = ans.lower()

    has_situation = any(k in ans_low for k in ["saat", "ketika", "waktu", "di perusahaan", "sebelumnya", "pada saat", "when", "during"])
    has_task = any(k in ans_low for k in ["tugas", "tanggung jawab", "target", "harus", "diminta", "peran", "responsible", "goal"])
    has_action = any(k in ans_low for k in ["saya melakukan", "saya menyusun", "saya membuat", "saya koordinasi", "langkah", "menggunakan", "menerapkan", "saya analisis", "saya cek", "saya selesaikan"])
    has_result = any(k in ans_low for k in ["hasil", "akhirnya", "berhasil", "meningkat", "berkurang", "tepat waktu", "persen", "%", "efisien", "sukses", "dampak", "result"])
    has_metrics = bool(re.search(r"\b\d+\s*(?:%|(?:persen|hari|jam|minggu|bulan|juta|miliar|orang|tim|proyek|klien)\b)", ans_low))

    # Try Gemini evaluation first when API key is available
    if api_key and word_count >= 5:
        try:
            from core.ai_drafter import call_gemini_api

            prompt = (
                "Kamu adalah HR Interview Coach Indonesia. Evaluasi jawaban latihan interview kandidat berikut menggunakan metode STAR.\n"
                f"Posisi: {role or '-'} di {company or '-'}\n"
                f"Pertanyaan: {question}\n"
                f"Jawaban Kandidat: {ans[:1500]}\n\n"
                "Kembalikan HANYA JSON valid tanpa markdown:\n"
                "{\n"
                '  "score": 0-100,\n'
                '  "grade": "Sangat Siap" | "Cukup Baik" | "Perlu Dipertajam",\n'
                '  "star_check": {"situation": true/false, "task": true/false, "action": true/false, "result": true/false},\n'
                '  "strengths": ["kelebihan 1", "kelebihan 2"],\n'
                '  "improvements": ["saran perbaikan 1", "saran perbaikan 2"],\n'
                '  "improved_answer": "versi jawaban yang diperbaiki agar lebih tajam & terstruktur (3-4 kalimat)"\n'
                "}"
            )
            raw = call_gemini_api(api_key, prompt, max_output_tokens=900, timeout=18)
            parsed = _extract_json_block(raw or "")
            if parsed and isinstance(parsed.get("score"), (int, float)):
                score = max(10, min(100, int(parsed["score"])))
                sc = parsed.get("star_check") if isinstance(parsed.get("star_check"), dict) else {}
                return {
                    "score": score,
                    "grade": parsed.get("grade") or ("Sangat Siap" if score >= 80 else "Cukup Baik" if score >= 65 else "Perlu Dipertajam"),
                    "star_check": {
                        "situation": bool(sc.get("situation", has_situation)),
                        "task": bool(sc.get("task", has_task)),
                        "action": bool(sc.get("action", has_action)),
                        "result": bool(sc.get("result", has_result)),
                    },
                    "strengths": [str(x).strip() for x in (parsed.get("strengths") or [])[:3] if str(x).strip()],
                    "improvements": [str(x).strip() for x in (parsed.get("improvements") or [])[:3] if str(x).strip()],
                    "improved_answer": str(parsed.get("improved_answer") or "").strip(),
                    "ai_engine": "gemini-2.5-flash",
                }
        except Exception as e:
            log.warning("InterviewEval Gemini fallback: %s", e)

    # Local STAR rubric evaluation
    score = 38
    if word_count >= 25:
        score += 12
    if word_count >= 50:
        score += 8
    if has_situation:
        score += 10
    if has_task:
        score += 9
    if has_action:
        score += 11
    if has_result:
        score += 10
    if has_metrics:
        score += 7
    if word_count < 12:
        score = min(score, 45)
    score = max(20, min(96, score))

    grade = "Sangat Siap" if score >= 80 else ("Cukup Baik" if score >= 65 else "Perlu Dipertajam")

    strengths = []
    if word_count >= 30:
        strengths.append("Panjang jawaban sudah memadai untuk menjelaskan konteks tanpa terlalu singkat.")
    if has_action:
        strengths.append("Sudah menjelaskan langkah konkret yang diambil secara personal (Action).")
    if has_result:
        strengths.append("Sudah menyinggung hasil atau dampak dari tindakan yang dilakukan (Result).")
    if has_metrics:
        strengths.append("Bagus! Anda menyertakan angka/ukuran terukur yang membuat jawaban jauh lebih meyakinkan.")
    if not strengths:
        strengths.append("Inti jawaban sudah mulai mengarah ke topik pertanyaan.")

    improvements = []
    if not has_situation:
        improvements.append("Awali dengan konteks singkat (Situation): kapan dan di proyek/perusahaan mana kejadian berlangsung.")
    if not has_task:
        improvements.append("Perjelas tanggung jawab atau target spesifik Anda (Task) agar peran Anda tidak kabur.")
    if not has_action:
        improvements.append("Tambahkan 1–2 langkah konkret yang Anda lakukan sendiri (gunakan 'Saya menyusun / menganalisis / menyelesaikan...').")
    if not has_result or not has_metrics:
        improvements.append("Tutup dengan hasil terukur (Result), misalnya persentase efisiensi, ketepatan deadline, atau apresiasi tim.")
    if word_count < 25:
        improvements.append("Jawaban masih terlalu singkat; kembangkan menjadi 3–4 kalimat terstruktur (sekitar 45–80 kata).")
    if not improvements:
        improvements.append("Struktur STAR dan metrik sudah lengkap! Latih penyampaian secara lisan agar tetap natural dalam 60–90 detik.")

    improved_answer = (
        f"Saat menangani peran terkait {role or 'pekerjaan sebelumnya'}, {ans.rstrip('.')} "
        f"Secara spesifik, saya memetakan prioritas, menerapkan langkah verifikasi terstruktur, dan berkoordinasi aktif dengan tim terkait "
        f"sehingga target berhasil diselesaikan tepat waktu dengan tingkat akurasi tinggi."
        if ans
        else "Tuliskan dulu draf jawaban Anda (minimal 2–3 kalimat) agar AI dapat mengevaluasi struktur STAR-nya."
    )

    return {
        "score": score,
        "grade": grade,
        "star_check": {
            "situation": has_situation,
            "task": has_task,
            "action": has_action,
            "result": has_result,
        },
        "strengths": strengths[:3],
        "improvements": improvements[:3],
        "improved_answer": improved_answer,
        "ai_engine": "local-star-engine",
    }
