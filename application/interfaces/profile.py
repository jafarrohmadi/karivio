"""
application/interfaces/profile.py
Ports for the profile, vault and CV-import use cases.
"""
from typing import Any, Dict, Mapping, Optional, Protocol


class ProfileStore(Protocol):
    def get(self, user: Optional[Mapping[str, Any]] = None, vault_key: Optional[str] = None, _allow_unencrypted_init: bool = False) -> Dict[str, Any]: ...

    def save(self, data: Dict[str, Any], user: Optional[Mapping[str, Any]] = None, vault_key: Optional[str] = None) -> None: ...

    def is_encrypted(self, record: Optional[Dict[str, Any]]) -> bool: ...


class Keyring(Protocol):
    """Unlocked vault PINs, kept in process memory only."""

    def get(self, user_id: str) -> Optional[str]: ...

    def set(self, user_id: str, pin: str) -> None: ...

    def pop(self, user_id: str) -> None: ...


class ConfigStore(Protocol):
    def load(self) -> Dict[str, Any]: ...

    def save(self, config: Dict[str, Any]) -> None: ...


class CandidateRecords(Protocol):
    def find(self, user_id: str) -> Optional[Dict[str, Any]]: ...


class VaultCrypto(Protocol):
    def decrypt(self, payload: str, pin: str) -> Optional[str]: ...


class CvDocuments(Protocol):
    def extract_text(self, raw: bytes, filename: str) -> str: ...

    def parse(self, raw_text: str, api_key: str, user_id: str, tier: str) -> Dict[str, Any]: ...


class AtsCvPdf(Protocol):
    def render(self, profile: Dict[str, Any], output_path: str) -> None: ...


class GeneratedFiles(Protocol):
    def path_for(self, filename: str) -> str: ...

    def write(self, filename: str, content: bytes) -> str: ...

    def record(self, user_id: str, original_filename: str, output_filename: str, path: str, matched_count: int) -> None: ...
