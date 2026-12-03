"""
schemas/tracker.py
Request bodies for the Q&A bank, application tracker and HR-message endpoints.
"""
from typing import Annotated, Optional

from pydantic import BeforeValidator

from schemas.base import RequestModel, Scalar, Text


class QuestionRequest(RequestModel):
    question: Text = ""
    answer: Text = ""
    category: Text = "Umum"


class AnswerRequest(RequestModel):
    answer: Text = ""


class JobCheckRequest(RequestModel):
    job_id: Scalar = ""
    url: Text = ""
    title: Text = ""
    company: Text = ""


class ApplicationCreateRequest(RequestModel):
    job_id: Scalar = ""
    title: Text = ""
    company: Text = ""
    platform: Text = "Jobstreet"
    location: Text = "Jakarta"
    salary_range: Text = ""
    url: Text = ""
    status: Text = "APPLIED"
    notes: Text = ""
    allow_duplicate: Optional[bool] = False


class StatusUpdateRequest(RequestModel):
    status: Text = "APPLIED"
    notes: Optional[str] = None
    interview_date: Optional[str] = None


def _option_strings(value):
    """Options as at most 30 strings of 200 chars: numbers crashed the drafter, and very long lists
    pushed the prompt past its length cap, cutting off the rules at the end."""
    if value is None:
        return None
    if not isinstance(value, list):
        return []
    out = []
    for item in value[:30]:
        if isinstance(item, dict):
            item = item.get("text") or item.get("label") or item.get("value") or ""
        text = str(item).strip()[:200] if item is not None else ""
        if text:
            out.append(text)
    return out


class DraftQuestionRequest(RequestModel):
    question: Text = ""
    options: Annotated[Optional[list], BeforeValidator(_option_strings)] = None


class SyncHrMessageRequest(RequestModel):
    raw_text: Text = ""
    subject: Text = ""
    company: Text = ""
    role: Text = ""
    birth_date: Scalar = ""
