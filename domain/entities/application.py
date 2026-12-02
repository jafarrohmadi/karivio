"""
domain/entities/application.py
A job application tracked in the CRM (table `applied_jobs`).
"""
from dataclasses import asdict, dataclass, fields
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Application:
    job_id: str
    platform: str
    title: str
    url: str = ""
    company: Optional[str] = None
    location: Optional[str] = None
    salary_range: str = ""
    status: str = "APPLIED"
    notes: str = ""
    interview_date: str = ""
    recruiter_name: str = ""
    recruiter_contact: str = ""
    user_id: str = ""
    applied_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> "Application":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in dict(row).items() if k in names})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
