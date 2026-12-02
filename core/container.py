"""
core/container.py
Composition root: builds use cases from concrete adapters. Controllers receive them with
FastAPI's Depends(...); tests build the same use cases with in-memory fakes instead.
"""
from application.usecases.billing.activate_trial import ActivateTrial
from application.usecases.billing.create_payment_order import CreatePaymentOrder
from application.usecases.billing.list_payments import ListPayments
from core.auth import calculate_unique_code, generate_invoice_no
from core.database import db
from infrastructure.adapters.billing import SqlActivityLog, SqlPaymentRepository, SqlTrialRepository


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
