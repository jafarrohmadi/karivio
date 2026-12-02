"""
core/container.py
Composition root: builds use cases from concrete adapters. Controllers receive them with
FastAPI's Depends(...); tests build the same use cases with in-memory fakes instead.
"""
from application.usecases.auth.account import DeleteAccount, GetReferralSummary, RevokeSessions
from application.usecases.auth.login import Login
from application.usecases.auth.password_reset import RequestPasswordReset, ResetPassword
from application.usecases.auth.register import Register
from application.usecases.billing.activate_trial import ActivateTrial
from application.usecases.billing.create_payment_order import CreatePaymentOrder
from application.usecases.billing.list_payments import ListPayments
from core.auth import calculate_unique_code, generate_invoice_no, generate_session_token
from core.database import db
from infrastructure.adapters.auth import (
    CandidateProfileInitializer,
    InMemoryLoginThrottle,
    Pbkdf2PasswordHasher,
    SmtpResetLinkSender,
    SqlReferralRepository,
    SqlSessionRepository,
    SqlStarterAnswers,
    SqlUserRepository,
)
from infrastructure.adapters.billing import SqlActivityLog, SqlPaymentRepository, SqlTrialRepository


# ---- billing ----------------------------------------------------------------------------------
def create_payment_order_usecase() -> CreatePaymentOrder:
    return CreatePaymentOrder(
        payments=SqlPaymentRepository(db.payments),
        activity=SqlActivityLog(db.activity),
        new_invoice_no=generate_invoice_no,
        new_unique_code=calculate_unique_code,
    )


def list_payments_usecase() -> ListPayments:
    return ListPayments(SqlPaymentRepository(db.payments))


def activate_trial_usecase() -> ActivateTrial:
    return ActivateTrial(SqlTrialRepository(db.users), SqlActivityLog(db.activity))


# ---- authentication ---------------------------------------------------------------------------
def login_usecase() -> Login:
    return Login(
        users=SqlUserRepository(db.users),
        sessions=SqlSessionRepository(db.sessions),
        hasher=Pbkdf2PasswordHasher(),
        throttle=InMemoryLoginThrottle(),
        activity=SqlActivityLog(db.activity),
        new_token=generate_session_token,
    )


def register_usecase() -> Register:
    return Register(
        users=SqlUserRepository(db.users),
        sessions=SqlSessionRepository(db.sessions),
        hasher=Pbkdf2PasswordHasher(),
        profiles=CandidateProfileInitializer(),
        starters=SqlStarterAnswers(db.qa),
        referrals=SqlReferralRepository(db.referrals),
        activity=SqlActivityLog(db.activity),
        new_token=generate_session_token,
    )


def revoke_sessions_usecase() -> RevokeSessions:
    return RevokeSessions(SqlSessionRepository(db.sessions))


def delete_account_usecase() -> DeleteAccount:
    return DeleteAccount(SqlUserRepository(db.users), Pbkdf2PasswordHasher(), SqlActivityLog(db.activity))


def referral_summary_usecase() -> GetReferralSummary:
    return GetReferralSummary(SqlReferralRepository(db.referrals))


def request_password_reset_usecase() -> RequestPasswordReset:
    return RequestPasswordReset(
        SqlUserRepository(db.users), SqlSessionRepository(db.sessions), SmtpResetLinkSender(), generate_session_token
    )


def reset_password_usecase() -> ResetPassword:
    return ResetPassword(SqlSessionRepository(db.sessions), Pbkdf2PasswordHasher())
