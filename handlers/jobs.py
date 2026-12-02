#!/usr/bin/env python3
"""
handlers/jobs.py
Job match score (browser extension) and live job discovery (mobile quick-apply).
Rules live in domain/jobs.py; flows in application/usecases/forms/jobs.py.
"""
from fastapi import APIRouter, Depends, Request

from application.usecases.forms.jobs import DiscoverJobs, ScoreJobMatch
from core.authz import require_user
from core.container import discover_jobs_usecase, score_job_match_usecase
from core.deps import get_active_vault_key, get_current_user
from schemas.forms import MatchScoreRequest

router = APIRouter(tags=["jobs"])


@router.post("/api/jobs/match-score")
def api_jobs_match_score(payload: MatchScoreRequest, request: Request, usecase: ScoreJobMatch = Depends(score_job_match_usecase)):
    """Live match score and keyword gap for a job being viewed (JobStreet / LinkedIn / Glints / ATS)."""
    user = require_user(get_current_user(request))
    return usecase.execute(
        user,
        payload.job_title or payload.title,
        payload.company,
        payload.job_description or payload.description,
    )


@router.get("/api/jobs/discover")
def api_jobs_discover(
    request: Request, keyword: str = "", location: str = "", limit: int = 12, min_salary: int = 0, strict_area: bool = True,
    usecase: DiscoverJobs = Depends(discover_jobs_usecase),
):
    """Active jobs with match score and salary/area filters, for mobile and web quick-apply."""
    user = require_user(get_current_user(request))
    return usecase.execute(user, get_active_vault_key(user, request), keyword, location, limit, min_salary, strict_area)
