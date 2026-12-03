"""
services/job_discovery.py
Live job discovery from JobStreet's public search API with area, salary,
blacklist and duplicate filters. No FastAPI or database dependencies.
"""
import json
import re
from typing import Dict, List

from domain.jobs import matches_area_filter
import logging

log = logging.getLogger(__name__)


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
                # Whole words: "intern" must not drop "Internal Auditor" or "PT Astra International".
                if any(re.search(r"(?<![a-z0-9])" + re.escape(b) + r"(?![a-z0-9])", combined_low) for b in default_blocks if b):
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
        log.warning("JobStreet live discovery failed: %s", e)
    return results
