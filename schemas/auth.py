"""
schemas/auth.py
Request bodies for authentication, registration and account endpoints.
"""
from schemas.base import RequestModel, Text


class LoginRequest(RequestModel):
    email: Text = ""
    password: Text = ""


class RegisterRequest(RequestModel):
    email: Text = ""
    full_name: Text = ""
    name: Text = ""  # legacy alias for full_name
    whatsapp: Text = ""
    password: Text = ""
    referral_code: Text = ""


class DeleteAccountRequest(RequestModel):
    password: Text = ""


class ForgotPasswordRequest(RequestModel):
    email: Text = ""


class ResetPasswordRequest(RequestModel):
    token: Text = ""
    new_password: Text = ""
    password: Text = ""  # legacy alias for new_password
