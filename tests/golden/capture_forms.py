"""
Golden master for the HR form fillers: fill_hr_biodata_excel (core/excel_filler.py) and
parse_hr_message / build_hr_questionnaire_reply (services/hr_message.py).
Runs every synthetic form and HR message against several profiles with the clock frozen,
then dumps the observable output. Run before and after a refactor and diff the two files:
    python tests/golden/capture_forms.py /tmp/forms_before.json
    python tests/golden/compare.py /tmp/forms_before.json /tmp/forms_after.json
"""
import datetime as _real_dt
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import openpyxl  # noqa: E402
from core import ai_drafter  # noqa: E402
from core import excel_filler  # noqa: E402
from services import hr_message  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATE = os.path.join(ROOT, "static", "templates", "Formulir_Biodata_Pelamar_Karivio.xlsx")


class FrozenDatetime(_real_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 3, 9, 10, 30, 0)


excel_filler.datetime = FrozenDatetime


# ----------------------------------------------------------------------
# Profiles
# ----------------------------------------------------------------------
EXP_RICH = [
    {"company": "PT Maju Jaya", "title": "Senior Accountant", "initial_title": "Junior Accountant",
     "start_month": "Februari", "start_year": "2019", "is_current": True, "salary": "9500000",
     "industry": "Retail", "address": "Jl. Sudirman 1", "phone": "021-555", "company_size": 250,
     "subordinates": 3, "superior_title": "Finance Manager", "superior_name": "Ibu Rina",
     "superior_phone": "0811111", "description": "• Menyusun laporan keuangan bulanan\n- Rekonsiliasi bank\n* Pajak PPh 21\nAudit internal",
     "description_en": "Prepared monthly financial statements\nBank reconciliation"},
    {"company": "CV Sentosa", "title": "Staff Admin", "start_month": "7", "start_year": "2016",
     "end_month": "Jan", "end_year": "2019", "reason_for_leaving": "Kontrak selesai", "last_salary": "Rp 5.000.000",
     "description": "Input data\nArsip dokumen"},
    {"company": "", "title": "Freelance"},
    {"company": "PT Ketiga", "title": "Intern", "start_year": "2015", "end_year": "2016"},
]
EDU_RICH = [
    {"degree": "S1", "school": "Universitas Indonesia", "field_of_study": "Akuntansi", "grade": "3.55/4.00",
     "start_year": "2012", "end_year": "2016", "location": "Depok"},
    {"degree": "Magister", "level": "S2", "school": "UGM", "field_of_study": "Manajemen", "grade": "3.8",
     "start_year": "2017", "end_year": "2019"},
    {"degree": "Diploma", "school": "Politeknik Negeri", "field_of_study": "Perpajakan", "grade": "3.2",
     "start_year": "2009", "end_year": "2012"},
    {"degree": "SMA", "school": "SMAN 1 Bandung", "field_of_study": "IPA", "grade": "85",
     "start_year": "2006", "end_year": "2009", "location": "Bandung"},
]

PROFILES = {
    "empty": {},
    "demo": {
        "personal_info": {"full_name": "Alex Morgan", "first_name": "Alex"},
        "experiences": [{"company": "PT. Hadi Muda Berkarya", "title": "Tax Staff", "start_year": "2021",
                         "description": "Hitung pajak\nRekonsiliasi"},
                        {"company": "PT. Bussan Auto Finance", "title": "Tax Admin", "start_year": "2019", "end_year": "2021"},
                        {"company": "PT. Provis Garuda Services", "title": "Admin", "start_year": "2018", "end_year": "2019"}],
        "education": [{"degree": "Bachelor", "school": "Universitas Mercu Buana", "field_of_study": "Akuntansi",
                       "grade": "3.4", "start_year": "2015", "end_year": "2019"}],
        "skills": ["Accurate", "e-Faktur", "Excel", "SAP"],
        "target_position": "Tax Staff",
    },
    "rich_female": {
        "personal_info": {"first_name": "Siti", "last_name": "Rahma", "headline": "Accountant | Tax",
                          "city": "Bandung", "phone": "08123456789", "email": "siti@example.com",
                          "address": "Jl. Mawar 5", "ktp_address": "Jl. Melati 9", "nickname": "Siti",
                          "nik": "3201010101010001", "birth_place": "Bandung", "birth_date": "05/09/1995",
                          "religion": "Kristen", "blood_type": "A", "height": "160", "weight": "50",
                          "gender": "Perempuan", "marital_status": "Menikah", "residence_status": "Milik Sendiri",
                          "linkedin": "linkedin.com/in/siti", "instagram": "@siti", "nationality": "WNI",
                          "hobby": "Membaca", "summary": "Akuntan berpengalaman", "notice_period": "2 minggu",
                          "years_experience": "7 Tahun"},
        "experiences": EXP_RICH, "education": EDU_RICH,
        "skills": ["Accurate", "MYOB", "e-Faktur", "DJP Online", "Excel", "Python", "SQL", "Power BI",
                   "Tableau", "SAP", "Odoo", "Zahir"],
        "target_position": "Senior Accountant", "expected_salary": "12000000",
        "target_keywords": ["accounting"],
    },
    "male_divorced": {
        "personal_info": {"full_name": "Budi Santoso", "headline": "Software Engineer | Backend", "gender": "male",
                          "marital_status": "Cerai Hidup", "height": "tinggi", "religion": "Islam",
                          "birth_date": "1990-12-31", "phone": "0899"},
        "experiences": [{"company": "PT Tekno", "title": "Backend Developer", "start_year": "2020", "end_year": "2024",
                         "end_month": "Mar", "start_month": "13"}],
        "education": [{"degree": "Bachelor of Computer Science", "school": "ITB", "field_of_study": "Ilmu Komputer",
                       "gpa": "3.9"}],
        "skills": ["Python", "Go"],
        "target_keywords": ["software engineer"],
        "expected_salary": 20000000,
    },
    "single_minimal": {
        "first_name": "ignored",
        "personal_info": {"first_name": "Dewi", "marital_status": "Belum Menikah", "gender": "wanita"},
        "city": "Surabaya", "email": "dewi@example.com", "summary": "Fresh graduate",
        "skills": "Excel, Word",
        "target_keywords": ["warehouse staff"],
    },
}


# ----------------------------------------------------------------------
# Synthetic forms (each row is a list of cell values from column A)
# ----------------------------------------------------------------------
def kv(label):
    return [label, ":", None, None]


FORM_ID_KV = [["FORMULIR DATA PELAMAR"], ["Tanggal", ":", None]] + [kv(x) for x in [
    "Posisi yang Dilamar", "Nama Lengkap", "Nama Panggilan", "Jenis Kelamin", "Tempat/Tanggal Lahir", "Agama",
    "Golongan Darah", "Tinggi Badan / Berat Badan", "SIM A / SIM C", "No. HP / WhatsApp", "Alamat Email",
    "LinkedIn :", "IG :", "Alamat Domisili", "Alamat Sesuai KTP", "No. KTP", "Status Tempat Tinggal",
    "Status Perkawinan", "Kewarganegaraan", "Kota / Kabupaten", "Pendidikan Terakhir", "Universitas",
    "Jurusan", "IPK", "Tahun Lulus", "Pengalaman Kerja", "Ekspektasi Gaji", "Ketersediaan Bergabung",
    "Keahlian Utama", "Bahasa yang Dikuasai", "Ringkasan Profil",
]]

FORM_ID_KV2 = [["DATA DIRI"]] + [kv(x) for x in [
    "Nama Lengkap Ayah", "Nama Lengkap", "Panggilan", "JK", "TTL", "Tinggi Badan", "Berat Badan", "SIM",
    "Telepon Kantor", "Telepon", "LinkedIn", "Instagram", "Domisili", "NIK", "Status Pernikahan",
    "Kota Lahir", "Kota", "Pendidikan", "Lama Pengalaman", "Gaji yang Diharapkan", "Mulai Bekerja",
    "Kompetensi", "Tentang Saya", "I. Ringkasan Profil",
]]

FORM_EN_KV = [["APPLICATION FORM"], ["Date", ":", None]] + [kv(x) for x in [
    "Applied Position", "Full Name", "Nickname", "Gender", "Place, Date of Birth", "Religion", "Blood Type",
    "Height", "Weight", "Driving License", "Telephone and Mobile No.", "E-mail", "Current Address",
    "Address according to Personal Identity", "ID Number / TIN", "Marital Status", "Nationality", "City",
    "Last Education", "University", "Major", "GPA", "Graduation Year", "Years of Experience",
    "Expected Salary", "Notice Period", "Skills", "Languages", "Profile Summary", "Signature", "Employment History",
]]


def build_en_sections():
    rows = [["PERSONAL DATA FORM"], kv("Full Name"), kv("Applied Position"), kv("Address"),
            ["1. Formal Education"],
            ["Education Level", None, "School Name", None, "Major", None, "Location", None, "GPA", None, "Year"],
            ["University (Bachelor)"], ["University (Master)"], ["Academy"], ["High School"],
            ["Family Structure of your parents"],
            ["No", None, "Name", None, "Sex", None, "Date of Birth"], ["1st Child"], ["High School"],
            ["3. Foreign Language"], ["Language", None, "Speaking", None, "Writing"],
            [None, None, "Good", "Fair", "Good", "Fair"], [None],
            ["4. Computer Program"], ["Program"], [None, None, "Good", "Fair"], [None], [None], [None],
            ["Employment History"],
            ["Company Name (1)", None, None, None, None, "Number of Employees", None, None],
            ["Address", None, None], ["Phone", None, None], ["Duration", None, None],
            ["Initial Position", None, None, None, None, "Subordinates", None, None],
            ["Last Position", None, None], ["Salary", None, None],
            ["Direct Superior", None, None, None, "Position", None, None, "Name", None, None],
            ["Job Description", None, None], [None], ["Reason for leaving", None, None],
            ["Company Name (2)", None, None], ["Duration", None, None], ["Job Description", None, None], [None],
            ["Company Name (3)", None, None], ["Company Name (9)", None, None],
            kv("What is your hobby?"), kv("How do you spend your free time?"),
            kv("Why did you decide to apply for a job here?"), kv("Have you ever worked at our company?"),
            kv("Are you related to any of our employees?"), kv("Have you ever taken a psychological test?"),
            kv("Have you ever suffered from an illness?"),
            kv("Is there anyone in your family who often get health problems?"),
            kv("Expected salary:"), kv("Other facilities you expect"), kv("When are you willing to join?"),
            ["Information source", None, "Internet", None, "Newspaper"],
            ["Willing to be placed outside the city", None, "Yes", None, "No"],
            ["Preferred work environment", None, "Office", None, "Field"],
            ["Give your choices in order"], ["Finance", None, "IT", None], ["Marketing", None, "HRD", None],
            ["Warehouse", None, "PPIC", None], ["Maintenance", None, "Manufacturing", None]]
    rows += [[None]] * (176 - len(rows))
    rows += [["Name", ":", None], ["Date", ":", None]]
    return rows


def build_id_sections():
    rows = [["FORMULIR LAMARAN KERJA"], ["Riwayat Pekerjaan dan Pendidikan"], kv("Nama Lengkap"),
            ["Pilihan", None, "Laki-laki", None, "Perempuan"],
            ["Status", None, "Lajang", None, "Menikah", None, "Cerai"],
            ["Pendidikan Formal"],
            ["Jenjang", None, "Nama Sekolah", None, "Jurusan", None, "Kota", None, "Tahun"],
            ["Sarjana (S1)"], ["Magister (S2)"], ["Diploma (D3)"], ["SMA/SMK"],
            ["Pendidikan Non Formal"], ["Microsoft Word", None, None, "Bahasa Inggris"],
            ["Keterampilan dan Kemampuan"],
            ["Microsoft Word", None, None, "Bahasa Inggris", None, "Bahasa Indonesia"],
            ["Microsoft Excel", None, None, "Bahasa Mandarin", None, "Bahasa Inggris"],
            ["Power Point", None, None, "Bahasa Mandarin"],
            ["Data Orang Tua dan Saudara"],
            ["No", None, "Nama", None, None, "L/P", "TTL", None, "Pendidikan", "Pekerjaan"],
            ["Anak 1"], ["SMA"],
            ["Riwayat Pekerjaan"],
            ["Nama Perusahaan", ":", None], ["Jenis Usaha", ":", None],
            ["Jabatan Awal", ":", None, None, "Tahun", None], ["Jabatan Terakhir", ":", None, None, "Tahun", None],
            ["Gaji Terakhir", ":", None], ["Tanggal Masuk", ":", None], ["Tanggal Berakhir", ":", None],
            ["Nama Atasan", ":", None], ["No Handphone Atasan", ":", None], ["Alasan Berhenti", ":", None],
            ["Nama Perusahaan", ":", None], ["Jabatan Awal", ":", None],
            ["Nama Perusahaan", ":", None], ["Nama Perusahaan", ":", None], ["Nama Perusahaan", ":", None],
            ["Darimana anda mendengar lowongan ini?"], [None],
            ["Berapa besaran gaji yang diharapkan?"], [None],
            ["Apakah anda memiliki kenalan di perusahaan ini?"], [None],
            ["Sebutkan 3 alasan kenapa kami harus menerima anda"], [None], [None], [None],
            ["Kapan anda siap bergabung?"], [None],
            ["Bersedia ditempatkan di luar kota", None, "Ya", None, "Tidak"],
            ["Sumber informasi", None, "Internet", None, "Koran"],
            ["Lingkungan kerja", None, "Kantor", None, "Lapangan"],
            ["Berikan pilihan sesuai urutan"], ["Finance", None, "IT"], ["Warehouse", None, "Marketing"]]
    rows += [[None]] * (150 - len(rows))
    rows += [["Jakarta, ................"], ["(Nama Pelamar)"], ["Tanggal", ":", None]]
    return rows


FORM_ID_FIXED_EDU = [["FORMULIR"], ["Universitas (S1)"], ["Universitas (D3)"], ["University (Bachelor)"],
                     ["Strata 1"], ["Diploma"], ["Nama Lengkap", ":", None], ["Data Anggota Keluarga"],
                     ["Jenjang", None, "Institusi", None, "Jurusan", None, "IPK", None, "Tahun"],
                     ["Universitas (S2)"], ["Pria", None, "Wanita"], ["Kawin", None, "Lajang"]] + [[None]] * 50 + [
                     ["Lingkungan kerja"], ["Berapa besaran gaji yang diharapkan?"], [None],
                     ["Laki-laki", None, "Perempuan"]]


def write_form(rows, path, merges=()):
    wb = openpyxl.Workbook()
    ws = wb.active
    for r, row in enumerate(rows, 1):
        for c, v in enumerate(row, 1):
            if v is not None:
                ws.cell(row=r, column=c, value=v)
    for m in merges:
        ws.merge_cells(m)
    wb.save(path)


def sheet_dump(path):
    ws = openpyxl.load_workbook(path).active
    cells = {}
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None:
                cells[c.coordinate] = c.value if isinstance(c.value, (int, float, str)) else str(c.value)
    return {"cells": cells, "merged": sorted(str(m) for m in ws.merged_cells.ranges)}


def capture_excel(tmp):
    forms = {"template": TEMPLATE}
    specs = {
        "id_kv": (FORM_ID_KV, ()), "id_kv_merged": (FORM_ID_KV, ("C3:D3", "C4:D4", "C10:D10")),
        "id_kv2": (FORM_ID_KV2, ()), "en_kv": (FORM_EN_KV, ()),
        "en_sections": (build_en_sections(), ()), "id_sections": (build_id_sections(), ()),
        "fixed_edu": (FORM_ID_FIXED_EDU, ()),
    }
    for name, (rows, merges) in specs.items():
        p = os.path.join(tmp, f"in_{name}.xlsx")
        write_form(rows, p, merges)
        forms[name] = p
    out = {}
    for fname, fpath in forms.items():
        for pname, prof in PROFILES.items():
            dst = os.path.join(tmp, f"out_{fname}_{pname}.xlsx")
            try:
                count, matched = excel_filler.fill_hr_biodata_excel(fpath, dst, json.loads(json.dumps(prof)))
                res = {"count": count, "matched": matched, "sheet": sheet_dump(dst)}
            except Exception as exc:  # record crashes as behaviour too
                res = {"error": f"{type(exc).__name__}: {exc}"}
            out[f"excel/{fname}/{pname}"] = json.dumps(res, sort_keys=True, ensure_ascii=False, indent=0)
    return out


# ----------------------------------------------------------------------
# HR messages
# ----------------------------------------------------------------------
MESSAGES = {
    "questionnaire_id": (
        "Selamat siang, saya Rina, HR dari PT Sinar Abadi.\n"
        "Terima kasih telah melamar posisi: Finance Staff melalui JobStreet.\n"
        "Mohon dilengkapi data berikut:\n"
        "1. Nama lengkap:\n2. Usia:\n3. Domisili:\n4. Pendidikan terakhir & jurusan:\n5. IPK:\n"
        "6. Tahun lulus:\n7. Jenis kelamin:\n8. Status pernikahan:\n9. Agama:\n10. Keahlian / software:\n"
        "11. Perusahaan terakhir:\n12. Total pengalaman kerja:\n13. Deskripsi pekerjaan:\n"
        "14. Status saat ini: bekerja / tidak\n15. Ekspektasi gaji:\n16. Kapan bisa mulai bekerja?\n"
        "17. Bersedia interview offline?\n18. Email:\n19. No. HP / WhatsApp:\n20. LinkedIn:\n"
        "21. Waktu tempuh ke kantor?\n22. Apa motivasi Anda bergabung dengan tim marketing digital?\n"
        "- Hobi anda apa saja?\n"
        "Interview dijadwalkan 12 Maret 2026 pukul 14.00 WIB via https://meet.google.com/abc-defg-hij.\n"
        "Kami tunggu balasannya. Terima kasih."
    ),
    "invite_en": (
        "Dear Candidate,\nWe are pleased to invite you to a user interview for the position: Backend Engineer.\n"
        "Date: 2026-04-02 at 09:30 am, Zoom https://us02web.zoom.us/j/12345?pwd=x).\nRegards, PT Tekno Maju"
    ),
    "offer": "Selamat, Anda diterima! Offering letter terlampir. Mulai 01/05/2026. PT Bank Contoh Tbk",
    "rejected": "Mohon maaf, saat ini kami belum dapat melanjutkan proses Anda. Hormat kami, CV Kecil",
    "screening": "Your application is shortlisted. We are reviewing your application for role - Data Analyst.",
    "free_text": "Halo kak, kapan bisa ngobrol sebentar soal lowongan kemarin ya",
    "pm_time": "Interview tanggal 5 jan pukul 12:15 pm di kantor, posisi Admin Gudang di PT Logistik Raya.",
    "am_time": "Psikotes 7 Desember 2025 jam 12.05 am",
    "colon_choice": "Status saat ini: bekerja / tidak\nUsia: ...\nGaji: ____\nPengalaman terakhir:",
    "qa_bank": "Apakah anda bersedia lembur di akhir pekan?\nApakah bersedia datang langsung onsite?",
    "many_open": "\n".join(f"{i}. Ceritakan pengalaman unik nomor {i} anda?" for i in range(1, 9))
                 + "\nHobi:\nMotivasi melamar:\nSaya Andi dari tim rekrutmen.\nSaya andi, HR",
}
QA_LIST = [{"question": "Apakah bersedia lembur di akhir pekan?", "answer": "Ya, bersedia lembur."},
           {"question": "Bersedia datang langsung onsite ke kantor?", "answer": "Siap datang langsung."},
           {"question": "Kosong", "answer": ""}, "bukan dict"]


class FakeGemini:
    def __init__(self, mode):
        self.mode = mode
        self.calls = []

    def __call__(self, api_key, prompt, **kw):
        self.calls.append({"prompt": prompt, "kw": kw})
        if self.mode == "raise":
            raise RuntimeError("boom")
        if self.mode == "short":
            return "ok"
        if "<hrd_questions>" in prompt:
            n = prompt.split("</hrd_questions>")[0].count("\n") - 1
            if self.mode == "partial":
                return 'Berikut: ["Jawaban AI 1", "", "Jawaban AI 3"] selesai'
            if self.mode == "notlist":
                return "tidak ada array"
            return json.dumps([f"Jawaban AI {i + 1}" for i in range(max(n, 1))])
        return "  Terima kasih atas pesannya, saya bersedia dihubungi kapan saja.  "


def capture_hr():
    import datetime as dtmod
    out = {}
    orig = dtmod.datetime
    dtmod.datetime = FrozenDatetime  # hr_message imports `datetime as _dt` inside each function
    orig_call = ai_drafter.call_gemini_api
    try:
        for mname, msg in MESSAGES.items():
            parsed = hr_message.parse_hr_message(msg, subject="Undangan", company_hint="", role_hint="")
            out[f"parse/{mname}"] = json.dumps(parsed, sort_keys=True, ensure_ascii=False)
            out[f"parse_hints/{mname}"] = json.dumps(
                hr_message.parse_hr_message(msg, company_hint=" PT X ", role_hint="Staff "), sort_keys=True)
            for pname, prof in PROFILES.items():
                for qname, qa in (("qa", QA_LIST), ("noqa", [])):
                    res = hr_message.build_hr_questionnaire_reply(msg, prof, parsed, qa, user_id="u1")
                    out[f"reply/{mname}/{pname}/{qname}"] = json.dumps(res, sort_keys=True, ensure_ascii=False)
            for mode in ("full", "partial", "notlist", "raise", "short"):
                fake = FakeGemini(mode)
                ai_drafter.call_gemini_api = fake
                res = hr_message.build_hr_questionnaire_reply(msg, PROFILES["rich_female"], parsed, QA_LIST,
                                                              user_id="u2", tier="PRO", gemini_api_key=" key ")
                out[f"gemini/{mname}/{mode}"] = json.dumps({"res": res, "calls": fake.calls}, sort_keys=True,
                                                           ensure_ascii=False)
                ai_drafter.call_gemini_api = orig_call
        out["reply/non_dict_profile"] = json.dumps(repr(_safe(lambda: hr_message.build_hr_questionnaire_reply(
            "Usia:", [], {}, []))))
    finally:
        dtmod.datetime = orig
        ai_drafter.call_gemini_api = orig_call
    return out


def _safe(fn):
    try:
        return fn()
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"


def run():
    with tempfile.TemporaryDirectory() as tmp:
        out = capture_excel(tmp)
    out.update(capture_hr())
    return out


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else "/tmp/forms_golden.json"
    data = run()
    with open(dest, "w") as fh:
        json.dump(data, fh, sort_keys=True, ensure_ascii=False, indent=1)
    print(f"wrote {len(data)} cases to {dest}")
