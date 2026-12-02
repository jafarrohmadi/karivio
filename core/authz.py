#!/usr/bin/env python3
"""
core/authz.py
HTTP-facing authorisation helpers. The plan rules live in domain/entitlements.py; these wrappers
turn rule violations into HTTPException for controllers that have not moved to use cases.
"""
from typing import Any, Dict, Optional

from fastapi import HTTPException

from domain.entitlements import (  # noqa: F401  (re-exported: other modules import them from here)
    TIER_LIMITS,
    ensure_daily_quota,
    ensure_feature,
    get_tier_policy,
    normalize_tier,
)
from domain.exceptions import DailyQuotaReachedError, DomainError, FeatureNotInPlanError, NoActivePlanError

_STATUS = {FeatureNotInPlanError: 402, NoActivePlanError: 402, DailyQuotaReachedError: 429}


def require_user(user: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    if not user or not user.get("id"):
        raise HTTPException(
            status_code=401,
            detail="Sesi login diperlukan. Silakan masuk ke akun Karivio Anda terlebih dahulu.",
        )
    return user


def require_feature(user: Dict[str, Any], feature_key: str, feature_name: str) -> Dict[str, Any]:
    try:
        return ensure_feature(get_tier_policy(user), feature_key, feature_name)
    except DomainError as exc:
        raise HTTPException(status_code=_STATUS.get(type(exc), 400), detail=exc.message)


def check_daily_apply_quota(user: Dict[str, Any], today_applied: int) -> Dict[str, Any]:
    try:
        return ensure_daily_quota(get_tier_policy(user), today_applied)
    except DomainError as exc:
        raise HTTPException(status_code=_STATUS.get(type(exc), 400), detail=exc.message)
