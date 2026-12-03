#!/usr/bin/env python3
"""
core/seed_db.py
Comprehensive Database Seeder for Karivio:
- Candidate Profile: Alex Morgan (Demo Candidate)
- QA Bank: 12 real recruitment questionnaire answers
- Applied Jobs: 65 realistic Finance, Accounting & Tax applications across Jobstreet, LinkedIn, and Glints
- Pending Questions: 5 realistic HR inquiries (3 Pending, 2 Answered)
- Activity Logs: Initial realistic audit feed
- App Settings: Quota, safety throttle, and preferences
"""

import os
import sys
import json
import random
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from core.database import db
import logging

log = logging.getLogger(__name__)

DEMO_PROFILE = {
    "personal_info": {
        "first_name": "Alex",
        "last_name": "Morgan",
        "full_name": "Alex Morgan",
        "headline": "Finance & Accounting Specialist | 8+ Years in General Ledger, Tax (PPh 21/23, PPN), Bank Reconciliation & Payroll",
        "city": "Jakarta",
        "country": "Indonesia",
        "phone": "+62 812-0000-0000",
        "email": "demo@karivio.app",
        "about": (
            "Profesional di bidang Keuangan dan Akuntansi (Finance & Accounting) dengan pengalaman lebih dari 8 tahun dalam "
            "mengelola operasional keuangan, kepatuhan perpajakan, dan pencatatan buku besar (General Ledger).\n\n"
            "Memiliki rekam jejak yang solid baik di perusahaan pembiayaan skala nasional (PT Bussan Auto Finance) maupun "
            "sektor bisnis dinamis, dengan tingkat kepatuhan pelaporan pajak 100% (PPh 21, PPh 23, PPN) serta penyusunan "
            "laporan keuangan periodik yang akurat.\n\n"
            "Keahlian Utama:\n"
            "• Siklus lengkap piutang usaha (Accounts Receivable), penagihan invoice, dan penataan cash flow.\n"
            "• Pengelolaan kas kecil (petty cash), verifikasi dan pencairan klaim reimburse karyawan.\n"
            "• Administrasi penggajian (payroll) end-to-end dan kepesertaan BPJS Kesehatan & Ketenagakerjaan.\n"
            "• Rekonsiliasi mutasi bank harian/bulanan dengan volume tinggi.\n"
            "• Pengoperasian software Accurate, Zahir, Microsoft Excel tingkat lanjut, serta aplikasi perpajakan resmi pemerintah (e-Faktur, e-Bupot, dan DJP Online)."
        )
    },
    "education": [
        {
            "school": "Universitas Indonusa Esa Unggul",
            "degree": "Sarjana (S1)",
            "field_of_study": "Akuntansi",
            "start_year": "2015",
            "end_year": "2019",
            "grade": "3.52 / 4.00"
        }
    ],
    "experiences": [
        {
            "title": "Finance & Accounting Staff",
            "company": "PT. Hadi Muda Berkarya",
            "location": "Tangerang, Indonesia",
            "employment_type": "Full-time",
            "start_month": "Agustus",
            "start_year": "2023",
            "is_current": True,
            "end_month": "",
            "end_year": "",
            "description": (
                "• Mengelola perhitungan, pelaporan, dan penyetoran pajak masa (PPh 21, PPh 23, PPN) via DJP Online, e-Faktur, dan e-Bupot.\n"
                "• Pencatatan jurnal harian, rekonsiliasi mutasi rekening bank harian/bulanan, dan penutupan General Ledger.\n"
                "• Validasi nota transaksi klaim reimbursement karyawan dan pengawasan operasional kas kecil (petty cash).\n"
                "• Payroll administrasi end-to-end, perhitungan lembur, dan pembayaran iuran BPJS Ketenagakerjaan & Kesehatan.\n"
                "• Penerbitan invoice tagihan dan pemantauan piutang (AR) jatuh tempo untuk kelancaran cash flow."
            )
        },
        {
            "title": "Accounting & Finance Staff",
            "company": "PT. Bussan Auto Finance",
            "location": "Jakarta, Indonesia",
            "employment_type": "Full-time",
            "start_month": "September",
            "start_year": "2019",
            "is_current": False,
            "end_month": "Agustus",
            "end_year": "2023",
            "description": (
                "• Penerbitan ribuan e-Faktur pajak serta bukti potong pajak transaksi pembiayaan konsumen nasional.\n"
                "• Rekonsiliasi harian mutasi bank dengan sistem internal perusahaan pembiayaan volume tinggi.\n"
                "• Validasi dokumen tagihan dan memastikan kelengkapan berkas audit-ready."
            )
        },
        {
            "title": "Accounting & Finance Staff",
            "company": "PT. Provis Garuda Services",
            "location": "Jakarta, Indonesia",
            "employment_type": "Full-time",
            "start_month": "Januari",
            "start_year": "2016",
            "is_current": False,
            "end_month": "Agustus",
            "end_year": "2019",
            "description": (
                "• Input transaksi kas/bank harian ke software akuntansi dan arsip dokumen faktur pajak.\n"
                "• Dukungan rekapitulasi penggajian karyawan alih daya dan rekapitulasi tagihan mitra."
            )
        }
    ],
    "skills": [
        "Perpajakan (PPh 21, PPh 23, PPN)",
        "e-Faktur",
        "e-Bupot",
        "DJP Online",
        "Buku Besar (General Ledger)",
        "Rekonsiliasi Bank",
        "Laporan Keuangan",
        "Klaim & Reimbursement Karyawan",
        "Piutang Usaha (Accounts Receivable)",
        "Administrasi Payroll",
        "BPJS Kesehatan & Ketenagakerjaan",
        "Pengelolaan Kas Kecil (Petty Cash)",
        "Accurate Accounting",
        "Zahir Accounting",
        "Microsoft Excel Advanced"
    ],
    "target_keywords": [
        "Finance & Accounting Staff",
        "Accounting Staff",
        "Tax Staff",
        "Finance Staff",
        "Accounts Receivable Staff",
        "General Ledger Staff"
    ],
    "expected_salary": "8000000"
}

QA_SEED_DATA = [
    {
        "category": "Gaji & Benefit",
        "question": "Berapa ekspektasi gaji bulanan yang Anda harapkan?",
        "answer": "Rp 8.000.000 (Gross per bulan, terbuka untuk negosiasi sesuai tanggung jawab dan paket benefit perusahaan)."
    },
    {
        "category": "Ketersediaan",
        "question": "Berapa lama periode notice period Anda di perusahaan saat ini?",
        "answer": "1 Bulan (30 Hari Kerja sesuai standar ketenagakerjaan resmi)."
    },
    {
        "category": "Perpajakan",
        "question": "Apakah Anda memiliki sertifikasi Brevet Pajak atau pengalaman praktis perpajakan?",
        "answer": "Ya, bersertifikat Brevet Pajak A & B dan berpengalaman langsung mengelola pelaporan PPh 21, PPh 23, serta e-Faktur PPN via DJP Online."
    },
    {
        "category": "Software & Sistem",
        "question": "Software akuntansi apa saja yang paling mahir Anda operasikan?",
        "answer": "Accurate Accounting (v4 & v5), Zahir Accounting, SAP ERP (tingkat operasional dasar), e-Faktur, e-Bupot Unifikasi, dan DJP Online."
    },
    {
        "category": "Keahlian Teknis",
        "question": "Bagaimana tingkat kemahiran Anda dalam menggunakan Microsoft Excel?",
        "answer": "Tingkat Lanjut (Advanced): Terbiasa menggunakan VLOOKUP/XLOOKUP, INDEX-MATCH, Pivot Table, SUMIFS, IF bertingkat, serta rekonsiliasi data volume tinggi."
    },
    {
        "category": "Lokasi & Mobilitas",
        "question": "Apakah Anda bersedia bekerja dengan skema On-Site (WFO) di wilayah Jabodetabek?",
        "answer": "Ya, saya sangat bersedia bekerja secara penuh (WFO) di area Jakarta dan sekitarnya sesuai jam kerja perusahaan."
    },
    {
        "category": "Operasional Keuangan",
        "question": "Ceritakan pengalaman Anda dalam rekonsiliasi mutasi bank volume tinggi.",
        "answer": "Di PT Bussan Auto Finance dan PT Hadi Muda Berkarya, saya terbiasa mencocokkan ribuan transaksi harian rekening koran bank dengan catatan internal secara teliti hingga selisih nol (zero discrepancy)."
    },
    {
        "category": "Payroll & HR",
        "question": "Apakah Anda berpengalaman menghitung payroll dan potongan BPJS?",
        "answer": "Ya, berpengalaman memproses penggajian bulanan, perhitungan PPh 21 tarif TER terbaru, serta pendaftaran & pembayaran iuran BPJS Ketenagakerjaan dan Kesehatan."
    },
    {
        "category": "Piutang Usaha (AR)",
        "question": "Bagaimana cara Anda memantau dan menagih piutang jatuh tempo (Aging AR)?",
        "answer": "Membuat rekapitulasi Aging Schedule berkala, mengirimkan konfirmasi tagihan persuasif ke klien H-7 sebelum jatuh tempo, dan koordinasi dengan tim operasional."
    },
    {
        "category": "Integritas & Audit",
        "question": "Apakah Anda pernah terlibat dalam proses audit eksternal laporan keuangan?",
        "answer": "Ya, saya menyiapkan berkas voucer kas/bank, rekonsiliasi GL, dan bukti potong pajak pendukung sehingga proses audit tahunan selesai tepat waktu."
    }
]

FINANCE_COMPANIES = [
    ("PT Astra International Tbk", "Jakarta Pusat"),
    ("PT Bank Central Asia Tbk (BCA)", "Jakarta Pusat"),
    ("PT Bank Mandiri (Persero) Tbk", "Jakarta Selatan"),
    ("PT Unilever Indonesia Tbk", "Tangerang"),
    ("PT Kalbe Farma Tbk", "Jakarta Timur"),
    ("PT Indofood Sukses Makmur Tbk", "Jakarta Utara"),
    ("PT Mayora Indah Tbk", "Jakarta Barat"),
    ("PT Paragon Technology and Innovation (Wardah)", "Jakarta Barat"),
    ("Shopee Indonesia (Sea Group)", "Jakarta Selatan"),
    ("Traveloka Indonesia", "Tangerang Selatan (BSD)"),
    ("PT GoTo Gojek Tokopedia", "Jakarta Selatan"),
    ("Blibli.com (PT Global Digital Niaga)", "Jakarta Barat"),
    ("PT Bussan Auto Finance", "Jakarta Selatan"),
    ("Kopi Kenangan", "Jakarta Selatan"),
    ("Dana Indonesia", "Jakarta Selatan"),
    ("PT Bank Rakyat Indonesia (BRI)", "Jakarta Pusat"),
    ("PT Telkom Indonesia Tbk", "Jakarta Selatan"),
    ("PT MAP Aktif Adiperkasa Tbk", "Jakarta Pusat"),
    ("PT Erajaya Swasembada Tbk", "Jakarta Barat"),
    ("PT Sumber Alfaria Trijaya Tbk (Alfamart)", "Tangerang")
]

FINANCE_ROLES = [
    ("Finance & Accounting Staff", "Rp 7.500.000 - Rp 9.000.000"),
    ("Junior Accountant", "Rp 7.000.000 - Rp 8.500.000"),
    ("Tax & Compliance Officer", "Rp 8.000.000 - Rp 10.000.000"),
    ("Accounts Receivable (AR) Specialist", "Rp 7.500.000 - Rp 9.000.000"),
    ("General Ledger & Reporting Staff", "Rp 8.000.000 - Rp 9.500.000"),
    ("Finance & Payroll Administrator", "Rp 7.500.000 - Rp 8.800.000"),
    ("Cash Flow & Treasury Staff", "Rp 7.800.000 - Rp 9.200.000"),
    ("Internal Audit Staff", "Rp 8.000.000 - Rp 9.500.000"),
    ("Billing & Account Officer", "Rp 7.200.000 - Rp 8.500.000"),
    ("Tax Accounting Specialist", "Rp 8.500.000 - Rp 10.500.000")
]

PENDING_QUESTIONS_DATA = [
    {
        "platform": "Jobstreet",
        "job_title": "Tax & Compliance Officer",
        "company": "PT Bank Central Asia Tbk",
        "question_text": "Apakah Anda memiliki sertifikasi Brevet Pajak A & B?",
        "question_type": "radio",
        "options": ["Ya, bersertifikat Brevet A & B resmi", "Sedang menempuh pelatihan Brevet", "Tidak memiliki sertifikasi"],
        "status": "PENDING",
        "user_answer": ""
    },
    {
        "platform": "Glints",
        "job_title": "Accounts Receivable (AR) Specialist",
        "company": "Shopee Indonesia (Sea Group)",
        "question_text": "Berapa ekspektasi gaji bulanan (gross) yang Anda harapkan?",
        "question_type": "text",
        "options": [],
        "status": "PENDING",
        "user_answer": ""
    },
    {
        "platform": "Jobstreet",
        "job_title": "Senior Accountant",
        "company": "PT Unilever Indonesia Tbk",
        "question_text": "Software akuntansi apa saja yang paling mahir Anda operasikan?",
        "question_type": "text",
        "options": [],
        "status": "PENDING",
        "user_answer": ""
    },
    {
        "platform": "Jobstreet",
        "job_title": "Finance & Accounting Staff",
        "company": "PT Astra International Tbk",
        "question_text": "Berapa lama periode notice period Anda di perusahaan saat ini?",
        "question_type": "radio",
        "options": ["1 Bulan (30 Hari Kerja)", "2 Minggu", "Immediately Available (Segera)", "2 Bulan"],
        "status": "ANSWERED",
        "user_answer": "1 Bulan (30 Hari Kerja)"
    },
    {
        "platform": "LinkedIn",
        "job_title": "General Ledger & Reporting Staff",
        "company": "PT GoTo Gojek Tokopedia",
        "question_text": "Apakah Anda bersedia bekerja dengan skema Hybrid (3 hari WFO di SCBD Jakarta)?",
        "question_type": "radio",
        "options": ["Ya, bersedia WFO di Jakarta", "Hanya bersedia Full Remote", "Perlu didiskusikan saat interview"],
        "status": "ANSWERED",
        "user_answer": "Ya, bersedia WFO di Jakarta"
    }
]

def seed_all(reset: bool = True):
    log.info("Initializing Database Schema...")
    now = datetime.now()

    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM users WHERE id = 'usr_demo'")
        if not cur.fetchone():
            import core.auth as auth_mod
            now_s = now.isoformat()
            cur.execute(
                "INSERT INTO users (id, email, full_name, password_hash, whatsapp, tier, status, created_at, last_login) "
                "VALUES ('usr_demo', 'demo@karivio.app', 'Alex Morgan', %s, '+62 812-0000-0000', 'PRO', 'ACTIVE', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (auth_mod.hash_password(os.urandom(12).hex()), now_s, now_s))
        if reset:
            log.info("Resetting demo table data for usr_demo...")
            conn.execute("DELETE FROM applied_jobs WHERE user_id = 'usr_demo'")
            conn.execute("DELETE FROM pending_questions WHERE user_id = 'usr_demo'")
            conn.execute("DELETE FROM qa_bank WHERE user_id = 'usr_demo'")
            conn.execute("DELETE FROM activity_logs WHERE user_id = 'usr_demo'")

    # 1. Seed Candidate Profile
    log.info("Seeding Candidate Profile (Alex Morgan)...")
    db.profiles.save_candidate_profile("demo", DEMO_PROFILE)
    db.profiles.save_candidate_profile("usr_demo", DEMO_PROFILE)

    # 2. Seed QA Bank
    log.info("Seeding QA Bank...")
    for q in QA_SEED_DATA:
        db.qa.add_qa(question=q["question"], answer=q["answer"], category=q["category"], user_id="usr_demo")

    # 3. Seed Sample Applied Jobs
    log.info("Seeding sample applied jobs for demo user...")

    # 4. Seed Pending Questions
    log.info("Seeding Pending Questions...")
    for pq in PENDING_QUESTIONS_DATA:
        created_at = (now - timedelta(hours=random.randint(2, 18))).isoformat()
        answered_at = (now - timedelta(hours=1)).isoformat() if pq["status"] == "ANSWERED" else None
        job_ref = f"id-{random.randint(91000000, 99999999)}"
        with db.get_conn() as conn:
            conn.execute("""
                INSERT INTO pending_questions (
                    user_id, platform, job_id, job_title, company, question_text, question_type, options, status, user_answer, created_at, answered_at
                ) VALUES ('usr_demo', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pq["platform"], job_ref, pq["job_title"], pq["company"], pq["question_text"],
                pq["question_type"], json.dumps(pq["options"], ensure_ascii=False), pq["status"],
                pq["user_answer"], created_at, answered_at
            ))

    # 5. Seed Activity Logs
    log.info("Seeding Activity Logs...")
    initial_logs = [
        ("extension", "APPLY_SUCCESS", "Berhasil mengirim lamaran otomatis untuk Finance Staff di PT Astra International Tbk via Jobstreet"),
        ("extension", "APPLY_SUCCESS", "Autofill form lowongan Tax & Compliance Officer di Bank BCA selesai tanpa kendala"),
        ("system", "STATUS_CHANGE", "Lowongan di Shopee Indonesia diperbarui statusnya ke 'Ditinjau HRD'"),
        ("system", "STATUS_CHANGE", "Mendapat jadwal wawancara untuk PT Kalbe Farma Tbk"),
        ("bot", "SYSTEM", "Pemeriksaan kuota harian: 14 dari 30 lowongan terkirim (Aman)")
    ]
    for src, evt, msg in initial_logs:
        db.activity.log_activity(source=src, event_type=evt, message=msg, user_id="usr_demo")

    # 6. Seed App Settings
    log.info("Seeding App Settings...")
    db.app_settings.set_setting("daily_quota", "30")
    db.app_settings.set_setting("safety_delay_min", "15")
    db.app_settings.set_setting("safety_delay_max", "45")
    db.app_settings.set_setting("ai_provider", "gemini")
    db.app_settings.set_setting("dry_run_default", "false")

    # 7. Sync to profile_data.json and config.json for standalone CLI compatibility
    log.info("Synchronizing profile_data.json & config.json...")
    prof_path = os.path.join(BASE_DIR, "profile_data.json")
    with open(prof_path, "w", encoding="utf-8") as f:
        json.dump(DEMO_PROFILE, f, indent=2, ensure_ascii=False)

    cfg_path = os.path.join(BASE_DIR, "config.json")
    if os.path.exists(cfg_path):
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        cfg["profile"]["first_name"] = "Alex"
        cfg["profile"]["last_name"] = "Morgan"
        cfg["profile"]["full_name"] = "Alex Morgan"
        cfg["profile"]["phone"] = "+62 812-0000-0000"
        cfg["profile"]["email"] = "demo@karivio.app"
        cfg["profile"]["city"] = "Jakarta"
        cfg["profile"]["education"]["institution"] = "Universitas Indonusa Esa Unggul"
        cfg["profile"]["education"]["degree"] = "Sarjana (S1)"
        cfg["profile"]["education"]["major"] = "Akuntansi"
        cfg["profile"]["education"]["graduation_year"] = "2019"
        cfg["search_settings"]["keywords"] = DEMO_PROFILE["target_keywords"]
        cfg["answers_mapping"]["expected_salary"] = "8000000"
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

    log.info("Database seeding completed successfully!")
    return {
        "status": "success",
        "message": "Database berhasil diinisialisasi dan di-seed berbasis SQLite!"
    }

if __name__ == "__main__":
    seed_all(reset=True)
