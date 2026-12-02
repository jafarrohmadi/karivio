"""
handlers/error_mapping.py
Presentation-layer mapping from domain errors to HTTP status codes.
Domain code never mentions HTTP; add a line here when a new DomainError needs a non-400 status.
"""
from fastapi import HTTPException

from domain import exceptions as e

_STATUS = {
    e.NotFoundError: 404,
    e.VaultLockedError: 423,
    e.FeatureNotInPlanError: 402,
    e.NoActivePlanError: 402,
    e.DailyQuotaReachedError: 429,
    e.PermissionDeniedError: 403,
    e.ForbiddenPortalError: 403,
    e.WrongVaultPinError: 403,
    e.TooManyPendingInvoicesError: 429,
    e.RateLimitedError: 429,
    e.InvalidCredentialsError: 401,
    e.EmailAlreadyRegisteredError: 409,
    e.RegistrationFailedError: 500,
    e.ServiceFailureError: 500,
    e.PayloadTooLargeError: 413,
}


def http_error(exc: e.DomainError) -> HTTPException:
    """Anything not listed above is a client mistake (400)."""
    return HTTPException(status_code=_STATUS.get(type(exc), 400), detail=exc.message)
