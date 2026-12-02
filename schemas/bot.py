"""
schemas/bot.py
Request bodies for the autopilot worker and safety settings.
"""
from typing import Optional

from schemas.base import RequestModel, Text


class StartBotRequest(RequestModel):
    platform: Text = "jobstreet"
    keyword: Text = ""
    location: Text = ""
    max_applies: Optional[int] = 5
    dry_run: Optional[bool] = False


class SafetyUpdateRequest(RequestModel):
    daily_quota: Optional[int] = None


class PortalTrialRequest(RequestModel):
    platform: Text = ""
    portal_hash: Text = ""
