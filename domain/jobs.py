"""
domain/jobs.py
Job match scoring and the job-discovery query. Pure functions.
"""
import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Set, Tuple


def _has_word(keyword: str, text: str) -> bool:
    """Whole-word match: a plain substring check counted "excel" in "excellent" and "git" in "digital"."""
    low = (keyword or "").lower().strip()
    return bool(low) and re.search(r"(?<![a-z0-9])" + re.escape(low) + r"(?![a-z0-9])", (text or "").lower()) is not None


def compute_match(jd_keywords: List[str], corpus: str, job_title: str, display: Callable[[str], str]) -> Dict[str, Any]:
    """Score how well a profile `corpus` covers a job's keywords (35-98), falling back to title overlap."""
    hit = [_has_word(kw, corpus) for kw in jd_keywords]
    matched = [display(kw) for kw, ok in zip(jd_keywords, hit) if ok]
    missing = [display(kw) for kw, ok in zip(jd_keywords, hit) if not ok]
    if jd_keywords:
        ratio = len(matched) / len(jd_keywords)
        score = max(35, min(98, int(round(42 + ratio * 56))))
    else:
        tokens = [w for w in job_title.lower().split() if len(w) >= 3]
        hits = sum(1 for w in tokens if _has_word(w, corpus))
        score = max(48, min(92, int(round(55 + (hits / max(1, len(tokens))) * 35))))
    label = (
        "Sangat Cocok" if score >= 80
        else "Cocok" if score >= 68
        else "Cukup Cocok" if score >= 55
        else "Perlu Penyesuaian"
    )
    return {"score": score, "label": label, "matched": matched[:10], "missing": missing[:8], "total_keywords": len(jd_keywords)}


@dataclass(frozen=True)
class DiscoveryQuery:
    keyword: str
    location: str
    limit: int
    min_salary: int


def discovery_query(profile: Dict[str, Any], personal: Dict[str, Any], keyword: str, location: str, limit: int, min_salary: int) -> DiscoveryQuery:
    """Fill in a job search from the profile: headline as keyword, city as area, expected salary as floor."""
    kw = (keyword or "").strip()
    if not kw:
        kw = (personal.get("headline") or "Finance Accounting").split("|")[0].split(" - ")[0].strip() or "Finance Accounting"
    loc = (location or personal.get("city") or "Jakarta").strip()
    lim = max(4, min(20, int(limit or 12)))
    if not min_salary:
        from domain.bot import parse_salary_int
        min_salary = parse_salary_int(profile.get("expected_salary") or personal.get("expected_salary"))
    return DiscoveryQuery(kw, loc, lim, min_salary)


def applied_markers(applications: Iterable[Dict[str, Any]]) -> Tuple[Set[str], Set[Tuple[str, str]]]:
    """(job ids, (title, company) pairs) of jobs already applied to, for duplicate filtering."""
    rows = [a for a in applications if isinstance(a, dict)]
    ids = {str(a.get("job_id") or "").replace("js_", "") for a in rows}
    pairs = {((a.get("title") or "").lower(), (a.get("company") or "").lower()) for a in rows}
    return ids, pairs


def quick_copy(profile: Dict[str, Any], personal: Dict[str, Any], account_name: str, keyword: str, location: str) -> Dict[str, str]:
    """Ready-to-paste candidate details shown next to discovered jobs."""
    summary = (profile.get("summary") or personal.get("about") or f"Profesional berpengalaman di bidang {keyword}.").strip()
    return {
        "full_name": personal.get("full_name") or account_name or "Kandidat",
        "email": personal.get("email") or "",
        "phone": personal.get("phone") or "",
        "city": personal.get("city") or location,
        "expected_salary": str(profile.get("expected_salary") or personal.get("expected_salary") or "Sesuai standar perusahaan").strip(),
        "headline": personal.get("headline") or keyword,
        "summary": summary,
    }


AREA_ALIASES = {
    "jakarta raya": ("jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "jabodetabek", "remote", "wfh"),
    "jabodetabek": ("jakarta", "jakpus", "jaksel", "jakbar", "jakut", "jaktim", "tangerang", "bekasi", "depok", "bogor", "bsd", "karawaci", "cikarang", "remote", "wfh"),
    "jakarta selatan": ("jakarta selatan", "south jakarta", "jaksel", "scbd", "kuningan", "kemang", "tb simatupang", "senayan", "tebet", "pancoran", "cilandak", "setiabudi", "kebayoran"),
    "jakarta pusat": ("jakarta pusat", "central jakarta", "jakpus", "thamrin", "sudirman", "menteng", "tanah abang", "gambir", "kemayoran", "senen"),
    "jakarta barat": ("jakarta barat", "west jakarta", "jakbar", "grogol", "kebon jeruk", "puri indah", "kembangan", "slipi", "cengkareng"),
    "jakarta utara": ("jakarta utara", "north jakarta", "jakut", "kelapa gading", "sunter", "pik", "pantai indah kapuk", "pluit", "penjaringan"),
    "jakarta timur": ("jakarta timur", "east jakarta", "jaktim", "pulogadung", "cakung", "rawamangun", "kramat jati", "cawang"),
    "tangerang": ("tangerang", "tangsel", "bsd", "serpong", "karawaci", "alam sutera", "gading serpong", "bintaro", "cikupa"),
    "bekasi": ("bekasi", "cikarang", "tambun", "cibitung", "karawang"),
    "depok": ("depok", "margonda", "cinere", "sawangan", "cibubur"),
    "bandung": ("bandung", "cimahi", "sumedang", "jatinangor"),
    "surabaya": ("surabaya", "sidoarjo", "gresik"),
    "yogyakarta": ("yogyakarta", "jogja", "sleman", "bantul"),
    "jogja": ("yogyakarta", "jogja", "sleman", "bantul"),
    "semarang": ("semarang", "ungaran", "kendal"),
    "remote": ("remote", "wfh", "work from home", "kerja dari rumah", "jarak jauh"),
}


def matches_area_filter(job_location: str, target_area: str, strict_area: bool = True) -> bool:
    if not strict_area:
        return True
    loc = (job_location or "").strip().lower()
    target = (target_area or "").strip().lower()
    if not loc or not target or target in ("indonesia", "semua", "all"):
        return True
    for area in [a.strip() for a in target.split(",") if a.strip()]:
        if area in loc:
            return True
        aliases = AREA_ALIASES.get(area)
        if aliases and any(a in loc for a in aliases):
            return True
        if area == "jakarta" and any(k in loc for k in ("jakarta", "dki", "jaksel", "jakpus", "jakbar", "jakut", "jaktim", "scbd", "sudirman", "kuningan", "thamrin")):
            return True
    return False


def score_and_rank_jobs(live_jobs: List[Dict[str, str]], corpus) -> List[Dict[str, Any]]:
    """Attach a match score/label per job and order by recency within the 80+ then 70+ tiers."""
    scored_jobs = []
    for j in live_jobs:
        tokens = [w for w in j.get("title", "").lower().replace("&", " ").split() if len(w) >= 3]
        hits = sum(1 for t in tokens if _has_word(t, corpus))
        sc = max(58, min(96, int(round(62 + (hits / max(1, len(tokens))) * 32))))
        scored_jobs.append({
            **j,
            "platform": "JobStreet",
            "match_score": sc,
            "match_label": "Sangat Cocok" if sc >= 82 else ("Cocok" if sc >= 70 else "Cukup Cocok"),
        })

    # Urutkan terbaru dulu (listed_at DESC) di dalam masing-masing tier (80+ dulu, lalu 70+)
    scored_jobs.sort(key=lambda x: (x.get("listed_at") or "", x.get("match_score", 0)), reverse=True)
    tier_80 = [j for j in scored_jobs if j.get("match_score", 0) >= 80]
    tier_70 = [j for j in scored_jobs if 70 <= j.get("match_score", 0) < 80]
    if tier_80 or tier_70:
        scored_jobs = tier_80 + tier_70

    return scored_jobs


def build_fallback_job_cards(kw: str, loc: str, min_salary: int = 0) -> List[Dict[str, Any]]:
    """Search-link cards shown when the live portal API is unreachable or returns nothing."""
    import urllib.parse
    q_kw = urllib.parse.quote(kw)
    q_loc = urllib.parse.quote(loc)
    scored_jobs = [
        {
            "job_id": f"disc_js_{abs(hash(kw)) % 10000}",
            "title": f"{kw} — Lowongan Terbaru",
            "company": "Portal Lowongan Indonesia",
            "location": loc,
            "salary_range": "Kompetitif",
            "platform": "JobStreet",
            "match_score": 88,
            "match_label": "Sangat Cocok",
            "url": f"https://id.jobstreet.com/id/jobs?keywords={q_kw}&where={q_loc}&sortmode=ListedDate" + (f"&salaryrange={min_salary}-&salarytype=monthly" if min_salary >= 1_000_000 else ""),
        },
        {
            "job_id": f"disc_li_{abs(hash(kw + loc)) % 10000}",
            "title": f"{kw} (Easy Apply)",
            "company": "Jaringan Perusahaan Profesional",
            "location": loc,
            "salary_range": "Sesuai Pengalaman",
            "platform": "LinkedIn",
            "match_score": 85,
            "match_label": "Sangat Cocok",
            "url": f"https://www.linkedin.com/jobs/search/?keywords={q_kw}&location={q_loc}",
        },
        {
            "job_id": f"disc_gl_{abs(hash(loc + kw)) % 10000}",
            "title": f"{kw} — Karir Startup & Korporasi",
            "company": "Lowongan Aktif",
            "location": loc,
            "salary_range": "Negosiabel",
            "platform": "Glints",
            "match_score": 82,
            "match_label": "Sangat Cocok",
            "url": f"https://glints.com/id/opportunities/jobs/explore?keyword={q_kw}",
        },
    ]
    return scored_jobs
