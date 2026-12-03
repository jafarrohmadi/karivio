"""
application/usecases/tracker/applications.py
Job application CRM: list, duplicate check, create, edit, status, delete, follow-up templates.
"""
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.tracker import ApplicationRepository, CandidateProfiles, FollowupTemplates
from domain.exceptions import NotFoundError, ValidationFailedError
from domain.tracker import DEFAULT_COMPANY, DEFAULT_TITLE


# applied_jobs.job_id is VARCHAR(100)
MAX_JOB_ID_LENGTH = 100


class ListApplications:
    def __init__(self, apps: ApplicationRepository):
        self._apps = apps

    def execute(self, user_id: str, limit: int, platform: Optional[str], status: Optional[str], search: Optional[str]) -> Dict[str, Any]:
        result = self._apps.list(user_id, limit, platform, status, search)
        result.update(self._apps.counts(user_id))
        return result


class ListAllApplications:
    """Every application of the user, for CSV/Excel export."""

    def __init__(self, apps: ApplicationRepository):
        self._apps = apps

    def execute(self, user_id: str) -> List[Dict[str, Any]]:
        return self._apps.all(user_id)


class CheckJobApplied:
    def __init__(self, apps: ApplicationRepository):
        self._apps = apps

    def execute(self, user_id: str, job_id: str, url: str, title: str, company: str) -> Optional[Dict[str, Any]]:
        return self._apps.find_duplicate(user_id, job_id, url, title, company)


@dataclass(frozen=True)
class CreateApplicationCommand:
    user_id: str
    job_id: str
    title: str
    company: str
    platform: str
    location: str
    salary_range: str
    url: str
    status: str
    notes: str
    allow_duplicate: bool = False


@dataclass(frozen=True)
class CreateApplicationResult:
    created: bool
    job_id: str
    title: str
    company: str
    existing: Optional[Dict[str, Any]] = None


class CreateApplication:
    def __init__(self, apps: ApplicationRepository, activity: ActivityLog, clock: Callable[[], float] = time.time,
                 new_id: Callable[[], str] = lambda: uuid.uuid4().hex):
        self._apps, self._activity, self._clock, self._new_id = apps, activity, clock, new_id
    def execute(self, cmd: CreateApplicationCommand) -> CreateApplicationResult:
        title = cmd.title.strip() or DEFAULT_TITLE
        company = cmd.company.strip() or DEFAULT_COMPANY
        now = self._clock()
        job_id = (cmd.job_id or "").strip() or f"app-{self._new_id()}"
        if len(job_id) > MAX_JOB_ID_LENGTH:
            raise ValidationFailedError(f"ID lowongan terlalu panjang (maksimal {MAX_JOB_ID_LENGTH} karakter).")
        existing = self._apps.find_duplicate(cmd.user_id, cmd.job_id, cmd.url, title, company)
        if existing and not cmd.allow_duplicate:
            return CreateApplicationResult(False, existing.get("job_id", job_id), title, company, existing)

        platform = cmd.platform.strip()
        # record() merges into an existing title+company row and returns that row's id; reporting the
        # freshly generated id instead gave the client an id that does not exist (404 on later edits).
        recorded_id = self._apps.record(
            cmd.user_id,
            job_id=job_id,
            platform=platform,
            title=title,
            company=company,
            location=cmd.location.strip(),
            url=cmd.url.strip() or f"https://id.jobstreet.com/job-{int(now)}",
            status=cmd.status.strip(),
            notes=cmd.notes.strip(),
            salary_range=cmd.salary_range.strip(),
        )
        job_id = recorded_id if isinstance(recorded_id, str) and recorded_id else job_id
        source = "extension" if "ext_" in job_id else "user"
        self._activity.record(source, "APPLY_RECORDED", f"Lamaran dicatat: {title} di {company} ({platform}) oleh user {cmd.user_id}", user_id=cmd.user_id)
        return CreateApplicationResult(True, job_id, title, company)


class UpdateApplicationDetails:
    def __init__(self, apps: ApplicationRepository, activity: ActivityLog):
        self._apps, self._activity = apps, activity

    def execute(self, user_id: str, job_id: str, updates: Mapping[str, Any]) -> None:
        if not self._apps.update_details(user_id, job_id, updates):
            raise NotFoundError("Data lamaran tidak ditemukan.")
        self._activity.record("user", "UPDATE_DETAILS", f"Detail lowongan {job_id} berhasil diperbarui.", user_id=user_id)


class DeleteApplication:
    def __init__(self, apps: ApplicationRepository, activity: ActivityLog):
        self._apps, self._activity = apps, activity

    def execute(self, user_id: str, job_id: str) -> None:
        if not self._apps.delete(user_id, job_id):
            raise NotFoundError("Data lamaran tidak ditemukan.")
        self._activity.record("user", "DELETE_JOB", f"Lowongan ID #{job_id} dihapus dari CRM.", user_id=user_id)


class UpdateApplicationStatus:
    def __init__(self, apps: ApplicationRepository):
        self._apps = apps

    def execute(self, user_id: str, job_id: str, status: str, notes: Optional[str], interview_date: Optional[str]) -> None:
        self._apps.update_status(user_id, job_id, status or "APPLIED", notes, interview_date)


class GetFollowupTemplates:
    def __init__(self, apps: ApplicationRepository, profiles: CandidateProfiles, templates: FollowupTemplates):
        self._apps, self._profiles, self._templates = apps, profiles, templates

    def execute(self, user: Mapping[str, Any], job_id: str) -> Any:
        job = self._apps.get(user["id"], job_id)
        if not job:
            raise NotFoundError("Data lamaran tidak ditemukan.")
        return self._templates.generate(job, self._profiles.load(user))
