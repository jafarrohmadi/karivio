"""
schemas/billing.py
Request bodies for subscription and payment endpoints.
"""
from schemas.base import RequestModel, Text


class CreatePaymentRequest(RequestModel):
    plan_name: Text = "Platinum"
    name: Text = ""
    email: Text = ""
