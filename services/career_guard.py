"""
services/career_guard.py
Domain guard: keeps AI features scoped to job applications & HR communication.
Pure logic, no HTTP or database dependencies.
"""
import re


class CareerDomainError(ValueError):
    """Raised when text is off-topic or not recognisable as HR/career content."""


OFFTOPIC_ABUSE_RE = re.compile(
    r"\b(jelaskan\s+fungsi|apa\s+itu\s+pemrograman|buatkan\s+(kode|script|program|puisi|cerpen|artikel|makalah|essay)|tulis\s+(kode|script|puisi|cerpen)|resep\s+masakan|soal\s+matematika|pr\s+sekolah|chord\s+gitar|prediksi\s+(saham|crypto|togel)|tutorial\s+coding|explain\s+how\s+to\s+code|write\s+(a\s+)?poem|write\s+python\s+code)\b",
    re.IGNORECASE,
)
HR_CAREER_SIGNAL_RE = re.compile(
    r"\b(hrd|hr\b|recruiter|rekrutmen|talent|interview|wawancara|lamaran|melamar|cv\b|resume|posisi|jabatan|lowongan|gaji|salary|seleksi|administrasi|psikotes|offering|offer|jobstreet|linkedin|glints|kandidat|pengalaman|resign|bergabung|notice|kerja|bekerja|perusahaan|pt\.?|cv\.?|apply|application|hiring|role|position|screening|shortlist|onboarding|probation|kontrak|pkwt|pkwtt|kantor|divisi|departemen)\b",
    re.IGNORECASE,
)


def validate_career_domain(text: str, allow_short_screening: bool = False) -> None:
    """Raise CareerDomainError when text is off-topic or does not look like HR/career content."""
    clean_t = (text or "").strip()
    if OFFTOPIC_ABUSE_RE.search(clean_t):
        raise CareerDomainError("Permintaan ditolak: fitur AI Karivio khusus untuk lamaran kerja & komunikasi HRD (bukan asisten umum / tugas coding).")
    if not allow_short_screening and not HR_CAREER_SIGNAL_RE.search(clean_t):
        raise CareerDomainError("Pesan tidak terdeteksi sebagai email/chat HRD atau lamaran kerja. Tempel pesan asli dari HRD/rekruter.")
