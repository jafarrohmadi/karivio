"""
application/usecases/forms/pdf_publisher.py
Turns an HTML document into a downloadable PDF: render it into the output folder and record who owns it,
so the anti-IDOR download check lets only that user (or an admin) fetch it.
"""
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from application.interfaces.forms import FormFiles, GeneratedForms, PdfRenderer
from domain.exceptions import ServiceFailureError
from domain.forms import ats_pdf_name

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExportedPdf:
    filename: str
    path: str


class PublishPdf:
    def __init__(self, renderer: PdfRenderer, files: FormFiles, forms: GeneratedForms,
                 now: Callable[[], datetime] = datetime.now):
        self._renderer, self._files, self._forms, self._now = renderer, files, forms, now

    def execute(self, user_id: str, html: str, person_name: str, source_label: str) -> ExportedPdf:
        filename = ats_pdf_name(person_name, self._now().strftime("%Y%m%d_%H%M%S"))
        path = self._files.output_path(filename)
        try:
            self._renderer.render(html, path)
        except Exception:
            log.exception("ATS PDF render failed")
            raise ServiceFailureError("Gagal merender PDF ATS. Silakan coba lagi.")
        try:  # a missing ownership record only weakens download history, so the export still succeeds
            self._forms.record(user_id, source_label, filename, path, 0, [])
        except Exception:
            log.exception("could not record PDF ownership")
        return ExportedPdf(filename, path)
