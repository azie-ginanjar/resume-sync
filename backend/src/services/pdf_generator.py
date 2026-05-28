"""
PDF Generator Service.

Uses Jinja2 to render the ATSDocumentPayload into HTML,
and WeasyPrint to convert that HTML into a PDF byte stream.
"""

from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

from src.domain.models import ATSDocumentPayload

# Setup Jinja2 environment pointing to the templates directory
TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
jinja_env = Environment(loader=FileSystemLoader(searchpath=str(TEMPLATES_DIR)))


class PDFGeneratorService:
    """Service to render payloads into PDFs."""

    @staticmethod
    def generate_cv_pdf(payload: ATSDocumentPayload) -> bytes:
        """Render the Resume template to a PDF byte stream."""
        template = jinja_env.get_template("ats_cv.html")
        html_string = template.render(payload=payload)
        # write_pdf() returns bytes when target is not provided
        pdf_bytes = HTML(string=html_string).write_pdf()
        return pdf_bytes

    @staticmethod
    def generate_cover_letter_pdf(payload: ATSDocumentPayload) -> bytes:
        """Render the Cover Letter template to a PDF byte stream."""
        template = jinja_env.get_template("ats_cover_letter.html")
        html_string = template.render(payload=payload)
        pdf_bytes = HTML(string=html_string).write_pdf()
        return pdf_bytes
