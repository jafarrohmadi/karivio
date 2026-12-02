"""
schemas/profile.py
Request bodies for profile vault endpoints.
(The profile document itself is free-form JSON and intentionally stays a dict.)
"""
from schemas.base import RequestModel, Text


class VaultUnlockRequest(RequestModel):
    vault_key: Text = ""
    pin: Text = ""  # legacy alias for vault_key


class SwitchProfileRequest(RequestModel):
    """Body is accepted for client compatibility but not used."""
