import pytest
from src.services.pdf_generator import PDFGeneratorService, jinja_env
from src.domain.models import ATSDocumentPayload

@pytest.fixture
def dummy_payload():
    return ATSDocumentPayload(
        candidate_name="John Doe",
        contact_info={"email": "john@example.com", "phone": "123-456-7890", "location": "NY"},
        professional_summary="Experienced software engineer focused on backend systems. At least 20 chars.",
        skills=["Python", "FastAPI"],
        work_experience=[{
            "company": "Tech Corp",
            "role": "Senior Developer",
            "duration": "2020 - Present",
            "bullets": [{"original": "Did stuff", "tailored": "Engineered things"}]
        }],
        cover_letter={
            "greeting": "Dear Hiring Manager,",
            "opening_hook": "I am excited.",
            "body_paragraphs": ["Here is why."],
            "closing": "Sincerely,"
        }
    )

def test_generate_cv_pdf(dummy_payload):
    pdf_bytes = PDFGeneratorService.generate_cv_pdf(dummy_payload)
    
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0
    # PDF magic number
    assert pdf_bytes.startswith(b"%PDF-")

def test_generate_cover_letter_pdf(dummy_payload):
    pdf_bytes = PDFGeneratorService.generate_cover_letter_pdf(dummy_payload)
    
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0
    assert pdf_bytes.startswith(b"%PDF-")

def test_ats_cv_html_compliance(dummy_payload):
    """Test that the rendered HTML follows ATS rules."""
    template = jinja_env.get_template("ats_cv.html")
    html_string = template.render(payload=dummy_payload)
    
    # Assert Semantic HTML exists
    assert "<h1>John Doe</h1>" in html_string
    assert "<h2>Professional Summary</h2>" in html_string
    assert "<ul>" in html_string
    
    # Assert NO tables
    assert "<table" not in html_string
    
    # Assert Fonts
    assert "Arial" in html_string

def test_ats_cover_letter_html_compliance(dummy_payload):
    template = jinja_env.get_template("ats_cover_letter.html")
    html_string = template.render(payload=dummy_payload)
    
    assert "<h1>John Doe</h1>" in html_string
    assert "<table" not in html_string
    assert "Arial" in html_string
