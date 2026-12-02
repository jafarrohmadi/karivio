"""
application/usecases/forms/jobs.py
Job match score for the browser extension, and live job discovery for the mobile quick-apply view.
"""
from typing import Any, Dict, Mapping, Optional

from application.interfaces.bot import JobFeed
from application.interfaces.forms import DocumentProfiles, JobMatchEngine
from application.interfaces.tracker import ApplicationRepository
from domain.bot import clean_blacklist
from domain.jobs import (
    applied_markers,
    build_fallback_job_cards,
    compute_match,
    discovery_query,
    quick_copy,
    score_and_rank_jobs,
)


class ScoreJobMatch:
    def __init__(self, profiles: DocumentProfiles, engine: JobMatchEngine):
        self._profiles, self._engine = profiles, engine

    def execute(self, user: Mapping[str, Any], job_title: str, company: str, job_description: str) -> Dict[str, Any]:
        profile = self._profiles.stored(user)
        title, comp, jd = job_title.strip(), company.strip(), job_description.strip()
        result = compute_match(self._engine.keywords(jd, title), self._engine.corpus(profile), title, self._engine.display)
        return {"status": "ok", "score": result["score"], "label": result["label"], "job_title": title, "company": comp,
                "matched": result["matched"], "missing": result["missing"], "total_keywords": result["total_keywords"]}


class DiscoverJobs:
    def __init__(self, profiles: DocumentProfiles, engine: JobMatchEngine, feed: JobFeed, apps: ApplicationRepository):
        self._profiles, self._engine, self._feed, self._apps = profiles, engine, feed, apps

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str], keyword: str, location: str, limit: int,
                min_salary: int, strict_area: bool) -> Dict[str, Any]:
        profile = self._profiles.vaulted(user, vault_key)
        personal = self._engine.personal(profile)
        query = discovery_query(profile, personal, keyword, location, limit, min_salary)
        applied = self._apps.list(user["id"], 500, None, None, None).get("jobs", [])
        ids, pairs = applied_markers(applied)
        live = self._feed.fetch(query.keyword, query.location, clean_blacklist(profile.get("blacklist_keywords")), pairs, ids,
                                query.limit, query.min_salary, strict_area=strict_area)
        jobs = score_and_rank_jobs(live, self._engine.corpus(profile))
        if not jobs:
            jobs = build_fallback_job_cards(query.keyword, query.location, query.min_salary)
        return {
            "status": "ok",
            "keyword": query.keyword,
            "location": query.location,
            "jobs": jobs,
            "quick_copy": quick_copy(profile, personal, user.get("full_name") or "Kandidat", query.keyword, query.location),
        }
