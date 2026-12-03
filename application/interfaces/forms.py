"""
application/interfaces/forms.py
Ports for form filling, CV tailoring, interview prep, job matching and apply-assist use cases.
"""
from typing import Any, BinaryIO, Dict, List, Mapping, Optional, Protocol, Tuple


class DocumentProfiles(Protocol):
    def stored(self, user: Mapping[str, Any]) -> Dict[str, Any]:
        """The saved profile (no vault decryption), used for generated documents."""

    def vaulted(self, user: Mapping[str, Any], vault_key: Optional[str]) -> Dict[str, Any]:
        """The profile decrypted with `vault_key`; personal fields are masked when the vault is locked."""

    def save(self, profile: Dict[str, Any], user: Mapping[str, Any]) -> None: ...


class AiKeys(Protocol):
    def gemini_key(self) -> str:
        """Saved key if any, else the environment key, else an empty string."""


class RateLimiter(Protocol):
    def hit(self, bucket: str, key: str, limit: int, window_sec: int, message: str) -> None: ...  # raises RateLimitedError


class FormFiles(Protocol):
    def new_upload_path(self, timestamp: str, safe_name: str) -> str: ...

    def output_path(self, name: str) -> str: ...

    def resolve_output(self, name: str) -> Optional[str]:
        """Absolute path of a generated file; raises PermissionDeniedError if it escapes the output folder."""

    def save_upload(self, path: str, stream: BinaryIO, max_bytes: int = 0) -> None: ...

    def size(self, path: str) -> int: ...

    def head(self, path: str, count: int = 8) -> bytes: ...

    def read(self, path: str) -> bytes: ...

    def exists(self, path: str) -> bool: ...

    def remove(self, path: str) -> None: ...

    def sample_template(self) -> str: ...


class GeneratedForms(Protocol):
    def record(self, user_id: str, original_filename: str, output_filename: str, path: str, matched_count: int, details: List[str]) -> None: ...

    def owner_of(self, output_filename: str) -> Optional[str]: ...

    def list(self, user_id: str, limit: int) -> List[Dict[str, Any]]: ...


class ExcelFiller(Protocol):
    def fill(self, input_path: str, output_path: str, profile: Dict[str, Any]) -> Tuple[int, List[str]]: ...


class CvEngine(Protocol):
    def tailor(self, profile: Dict[str, Any], job_title: str, company: str, job_description: str,
               extra_keywords: List[str], api_key: str) -> Dict[str, Any]: ...

    def render_html(self, profile: Dict[str, Any], tailored: Dict[str, Any], template: str) -> str: ...


class PdfRenderer(Protocol):
    def render(self, html: str, output_path: str) -> None: ...


class InterviewEngine(Protocol):
    def generate(self, profile: Dict[str, Any], role: str, company: str, job_description: str, interview_stage: str, api_key: str) -> Dict[str, Any]: ...

    def evaluate(self, question: str, user_answer: str, role: str, company: str, profile: Dict[str, Any], api_key: str) -> Dict[str, Any]: ...


class JobMatchEngine(Protocol):
    def keywords(self, job_description: str, job_title: str) -> List[str]: ...

    def corpus(self, profile: Dict[str, Any]) -> str: ...

    def display(self, keyword: str) -> str: ...

    def personal(self, profile: Dict[str, Any]) -> Dict[str, Any]: ...


class CvVariantStore(Protocol):
    def list(self, user_id: str, profile: Dict[str, Any]) -> Dict[str, Any]: ...

    def upsert(self, user_id: str, payload: Mapping[str, Any], profile: Dict[str, Any], max_variants: int) -> Dict[str, Any]: ...  # ValueError on limit

    def activate(self, user_id: str, variant_id: str) -> Optional[Dict[str, Any]]: ...

    def delete(self, user_id: str, variant_id: str) -> Dict[str, Any]: ...  # ValueError when not allowed


class LinkAutofillEngine(Protocol):
    def autofill(self, url: str, profile: Dict[str, Any], custom_title: str, custom_company: str, custom_location: str,
                 api_key: str, user_id: str) -> Dict[str, Any]: ...  # ValueError for unsupported links


class EmailDrafter(Protocol):
    def draft(self, job_text: str, profile: Dict[str, Any], to_email: str, title: str, company: str, language: str,
              api_key: str, user_id: str, use_gemini: bool) -> Dict[str, Any]: ...  # ValueError for unusable input


class CoverLetterWriter(Protocol):
    def write(self, job_text: str, profile: Dict[str, Any], title: str, company: str, language: str,
              api_key: str, user_id: str, use_gemini: bool, tier: str) -> Dict[str, Any]: ...  # ValueError for unusable input
