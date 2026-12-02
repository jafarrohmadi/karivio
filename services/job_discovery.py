"""
services/job_discovery.py
Live job discovery from JobStreet's public search API with area, salary,
blacklist and duplicate filters. No FastAPI or database dependencies.
"""
import json
from typing import Any, Dict, List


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


def fetch_live_jobstreet_jobs(
    keyword: str,
    location: str,
    blacklist_kws: List[str],
    applied_pairs: set,
    applied_ids: set,
    limit: int = 10,
    min_salary: int = 0,
    strict_area: bool = True,
) -> List[Dict[str, str]]:
    """
    Mengambil daftar lowongan asli secara live dari API publik JobStreet Indonesia via HTTP
    dengan filter gaji bulanan (salaryrange), filter ketat area/domisili, & anti-duplikat.
    """
    import urllib.parse
    import urllib.request

    results: List[Dict[str, str]] = []
    default_blocks = ["mandarin", "intern", "internship", "magang", "pkl", "freelance"] + list(blacklist_kws or [])
    try:
        kw_q = urllib.parse.quote(keyword or "Finance Accounting")
        raw_loc = (location or "Jakarta Raya").strip()
        primary_loc = raw_loc.split(",")[0].strip() or "Jakarta Raya"
        is_remote = primary_loc.lower() == "remote"
        where_q = "" if is_remote else f"&where={urllib.parse.quote(primary_loc)}"
        wa_q = "&workarrangement=3" if is_remote else ""
        sal_q = f"&salaryrange={min_salary}-&salarytype=monthly" if min_salary >= 1_000_000 else ""
        api_url = (
            f"https://id.jobstreet.com/api/jobsearch/v5/search"
            f"?siteKey=ID-Main&sourcesystem=houston&keywords={kw_q}{where_q}{wa_q}{sal_q}&sortmode=ListedDate&page=1&pageSize=40&locale=id-ID"
        )
        req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
            items = payload.get("data") or []
            for item in items:
                jid = str(item.get("id") or "").strip()
                title = str(item.get("title") or "").strip()
                comp = str((item.get("advertiser") or {}).get("description") or "Perusahaan").replace("\xa0", " ").strip()
                locs = item.get("locations") or []
                loc_lbl = str(locs[0].get("label") if locs else "").replace("\xa0", " ").strip()
                sal_lbl = str(item.get("salaryLabel") or "").replace("\xa0", " ").strip() or "Sesuai Kesepakatan"
                if not jid or not title:
                    continue
                if jid in applied_ids or (title.lower(), comp.lower()) in applied_pairs:
                    continue
                combined_low = f"{title} {comp}".lower()
                if any(b in combined_low for b in default_blocks if b):
                    continue
                if loc_lbl and not matches_area_filter(loc_lbl, raw_loc, strict_area=strict_area):
                    continue
                results.append({
                    "job_id": jid,
                    "title": title,
                    "company": comp,
                    "location": loc_lbl or primary_loc,
                    "salary_range": sal_lbl,
                    "listed_at": str(item.get("listingDate") or ""),
                    "posted_label": str(item.get("listingDateDisplay") or "").replace("\xa0", " ").strip(),
                    "url": f"https://id.jobstreet.com/id/job/{jid}"
                })
                if len(results) >= limit:
                    break
    except Exception as e:
        print(f"[JobStreet Live HTTP Discovery Warning] {e}")
    return results


def score_and_rank_jobs(live_jobs: List[Dict[str, str]], corpus) -> List[Dict[str, Any]]:
    """Attach a match score/label per job and order by recency within the 80+ then 70+ tiers."""
    scored_jobs = []
    for j in live_jobs:
        tokens = [w for w in j.get("title", "").lower().replace("&", " ").split() if len(w) >= 3]
        hits = sum(1 for t in tokens if t in corpus)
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
