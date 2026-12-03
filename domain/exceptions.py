"""
domain/exceptions.py
Business-rule violations. They carry a user-facing message and know nothing about HTTP;
the presentation layer decides which status code each one maps to.
"""


class DomainError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidPlanError(DomainError):
    pass


class PlanNotAvailableError(DomainError):
    pass


class DowngradeNotAllowedError(DomainError):
    pass


class PlanAlreadyActiveError(DomainError):
    pass


class TooManyPendingInvoicesError(DomainError):
    pass


class TrialNotEligibleError(DomainError):
    pass


# ---- authentication / account ------------------------------------------------------------------
class MissingCredentialsError(DomainError):
    pass


class InvalidCredentialsError(DomainError):
    pass


class RateLimitedError(DomainError):
    pass


class MissingFieldsError(DomainError):
    pass


class WeakPasswordError(DomainError):
    pass


class EmailAlreadyRegisteredError(DomainError):
    pass


class RegistrationFailedError(DomainError):
    pass


class InvalidEmailError(DomainError):
    pass


class InvalidResetTokenError(DomainError):
    pass


class WrongPasswordError(DomainError):
    pass


# ---- generic ------------------------------------------------------------------------------------
class NotFoundError(DomainError):
    pass


class ValidationFailedError(DomainError):
    pass


class OffTopicRequestError(DomainError):
    pass


# ---- profile vault ------------------------------------------------------------------------------
class VaultLockedError(DomainError):
    """Personal data cannot be read or written without the user's vault PIN (HTTP 423)."""


class WrongVaultPinError(DomainError):
    pass


# ---- plan entitlements --------------------------------------------------------------------------
class FeatureNotInPlanError(DomainError):
    """The user's plan does not include the requested feature (HTTP 402)."""


class NoActivePlanError(DomainError):
    pass


class DailyQuotaReachedError(DomainError):
    pass


class PermissionDeniedError(DomainError):
    pass


class ForbiddenPortalError(DomainError):
    """The portal account was already used for a trial on another Karivio account (HTTP 403)."""


# ---- files and uploads --------------------------------------------------------------------------
class UnsafeUrlError(DomainError):
    """A URL is malformed or points to an internal / non-public target."""


class PayloadTooLargeError(DomainError):
    pass


class ServiceFailureError(DomainError):
    """An external engine (PDF renderer, spreadsheet filler) failed; mapped to HTTP 500 with a safe message."""
