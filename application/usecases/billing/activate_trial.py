"""
application/usecases/billing/activate_trial.py
One-time free trial: 7 days, or 10 days when the user signed up through a referral.
"""
from dataclasses import dataclass

from application.interfaces.billing import TrialRepository
from application.interfaces.common import ActivityLog
from domain.exceptions import TrialNotEligibleError

DEFAULT_TRIAL_DAYS = 7
REFERRED_TRIAL_DAYS = 10


@dataclass(frozen=True)
class ActivateTrialCommand:
    user_id: str
    display_name: str
    whatsapp: str
    is_referred: bool


@dataclass(frozen=True)
class ActivateTrialResult:
    trial_days: int
    expires_at: str
    is_referred: bool


class ActivateTrial:
    def __init__(self, trials: TrialRepository, activity: ActivityLog):
        self._trials = trials
        self._activity = activity

    def execute(self, cmd: ActivateTrialCommand) -> ActivateTrialResult:
        days = REFERRED_TRIAL_DAYS if cmd.is_referred else DEFAULT_TRIAL_DAYS
        res = self._trials.activate(cmd.user_id, days=days, whatsapp=cmd.whatsapp)
        if not res.get("ok"):
            raise TrialNotEligibleError(res.get("detail") or "Akun Anda tidak memenuhi syarat Trial Gratis.")
        self._activity.record(
            "payment", "TRIAL_ACTIVATED",
            f"Trial Gratis {days} Hari (3 lamaran/hari) diaktifkan oleh {cmd.display_name}",
            user_id=cmd.user_id,
        )
        return ActivateTrialResult(trial_days=days, expires_at=res["expires_at"], is_referred=cmd.is_referred)
