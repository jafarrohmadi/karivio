"""
schemas/forms.py
Request bodies for CV, interview, job match, link autofill and email-apply endpoints.
"""
from typing import Optional

from schemas.base import RequestModel, Text


class CvTailorRequest(RequestModel):
    job_title: Text = ""
    company: Text = ""
    job_description: Text = ""
    template: Text = ""
    extra_keywords: Optional[list] = None


class CvExportRequest(CvTailorRequest):
    tailored: Optional[dict] = None


class QuickTailorRequest(RequestModel):
    job_title: Text = ""
    company: Text = ""
    job_description: Text = ""
    template: Text = ""


class InterviewGenerateRequest(RequestModel):
    role: Text = ""
    job_title: Text = ""
    company: Text = ""
    job_description: Text = ""
    interview_stage: Text = ""


class InterviewEvaluateRequest(RequestModel):
    question: Text = ""
    user_answer: Text = ""
    role: Text = ""
    company: Text = ""


class MatchScoreRequest(RequestModel):
    job_title: Text = ""
    title: Text = ""
    company: Text = ""
    job_description: Text = ""
    description: Text = ""


class AutofillLinkRequest(RequestModel):
    url: Text = ""
    title: Text = ""
    company: Text = ""
    location: Text = ""
    status: Text = ""
    record_to_crm: Optional[bool] = True


class DraftEmailRequest(RequestModel):
    job_text: Text = ""
    to_email: Text = ""
    title: Text = ""
    company: Text = ""
    language: Text = ""


class CoverLetterRequest(RequestModel):
    job_text: Text = ""
    title: Text = ""
    company: Text = ""
    language: Text = ""


class RecordEmailSentRequest(RequestModel):
    to_email: Text = ""
    title: Text = ""
    company: Text = ""
    subject: Text = ""
    location: Text = ""
