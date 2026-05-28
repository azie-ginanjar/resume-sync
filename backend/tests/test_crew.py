import pytest
from unittest.mock import patch, MagicMock

from src.services.crew import CVTailorCrew
from src.domain.models import ATSDocumentPayload

@pytest.fixture
def dummy_payload():
    return ATSDocumentPayload(
        candidate_name="John Doe",
        contact_info={"email": "john@example.com"},
        professional_summary="A summary that is at least twenty characters long to pass validation.",
        skills=["Python"],
        work_experience=[{
            "company": "Acme",
            "role": "Engineer",
            "duration": "2020-2022",
            "bullets": [{"original": "Did X", "tailored": "Achieved X"}]
        }],
        cover_letter={
            "greeting": "Dear Hiring Manager",
            "opening_hook": "Hook",
            "body_paragraphs": ["Body"],
            "closing": "Sincerely"
        }
    )

@patch("src.services.crew.Crew.kickoff")
def test_run_pipeline_success(mock_kickoff, dummy_payload):
    mock_result = MagicMock()
    # Mock the CrewOutput object to have the pydantic property
    mock_result.pydantic = dummy_payload
    mock_kickoff.return_value = mock_result
    
    crew_service = CVTailorCrew()
    result = crew_service.run_pipeline("raw cv", "job desc")
    
    assert isinstance(result, ATSDocumentPayload)
    assert result.candidate_name == "John Doe"
    mock_kickoff.assert_called_once()


@patch("src.services.crew.Crew.kickoff")
def test_run_pipeline_fallback(mock_kickoff, dummy_payload):
    mock_result = MagicMock()
    # Simulate missing pydantic property but raw json is present
    mock_result.pydantic = None
    mock_result.raw = dummy_payload.model_dump_json()
    mock_kickoff.return_value = mock_result
    
    crew_service = CVTailorCrew()
    result = crew_service.run_pipeline("raw cv", "job desc")
    
    assert isinstance(result, ATSDocumentPayload)
    assert result.candidate_name == "John Doe"
    mock_kickoff.assert_called_once()


@patch("src.services.crew.Crew.kickoff")
def test_run_pipeline_failure(mock_kickoff):
    mock_result = MagicMock()
    # Simulate missing pydantic and invalid raw JSON
    mock_result.pydantic = None
    mock_result.raw = "invalid json"
    mock_kickoff.return_value = mock_result
    
    crew_service = CVTailorCrew()
    
    with pytest.raises(ValueError):
        crew_service.run_pipeline("raw cv", "job desc")
