"""
schemas/tracker.py
Request bodies for the Q&A bank, application tracker and HR-message endpoints.
"""
from typing import Optional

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


class DraftQuestionRequest(RequestModel):
    question: Text = ""
    options: Optional[list] = None


class SyncHrMessageRequest(RequestModel):
    raw_text: Text = ""
    subject: Text = ""
    company: Text = ""
    role: Text = ""
    birth_date: Scalar = ""
