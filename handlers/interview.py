#!/usr/bin/env python3
"""
handlers/interview.py
AI interview practice controller. Flows live in application/usecases/forms/interview.py.
"""
from fastapi import APIRouter, Depends, Request

from application.usecases.forms.interview import EvaluateInterviewAnswer, GenerateInterviewPrep
from core.authz import require_user
from core.container import evaluate_answer_usecase, interview_prep_usecase
from core.deps import get_current_user
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.forms import InterviewEvaluateRequest, InterviewGenerateRequest

router = APIRouter(tags=["interview"])


@router.post("/api/interview/generate")
def api_interview_generate(payload: InterviewGenerateRequest, request: Request, usecase: GenerateInterviewPrep = Depends(interview_prep_usecase)):
    """8 role-specific interview questions with STAR answer guidance."""
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, payload.role or payload.job_title, payload.company, payload.job_description, payload.interview_stage)
    except DomainError as exc:
        raise http_error(exc)


@router.post("/api/interview/evaluate")
def api_interview_evaluate(payload: InterviewEvaluateRequest, request: Request, usecase: EvaluateInterviewAnswer = Depends(evaluate_answer_usecase)):
    """Feedback on a practice answer against the STAR structure."""
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, payload.question, payload.user_answer, payload.role, payload.company)
    except DomainError as exc:
        raise http_error(exc)
