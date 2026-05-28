"""
Unit Tests: Domain Models (Phase 1, T-1.5)

Validates the Pydantic domain models against:
- TC-4.3: Pydantic schema enforcement (valid payloads pass, malformed ones raise)
- Boundary conditions and field validators
"""

import pytest
from pydantic import ValidationError

from src.domain.models import (
    ATSDocumentPayload,
    ContactInfo,
    CoverLetter,
    ExperienceBullet,
    TaskStatusResponse,
    WorkExperience,
)


# Fixtures moved to conftest.py


# ============================================================
# TC-4.3: Schema Enforcement — Happy Path
# ============================================================

class TestATSDocumentPayload:
    def test_valid_payload_passes(self, valid_payload: dict) -> None:
        """TC-4.3: A correctly formed payload must deserialize without errors."""
        doc = ATSDocumentPayload.model_validate(valid_payload)
        assert doc.candidate_name == "Jane Doe"
        assert len(doc.skills) == 4
        assert len(doc.work_experience) == 1

    def test_json_round_trip(self, valid_payload: dict) -> None:
        """Ensure the model can serialize and deserialize to/from JSON without data loss."""
        doc = ATSDocumentPayload.model_validate(valid_payload)
        restored = ATSDocumentPayload.model_validate_json(doc.model_dump_json())
        assert doc == restored

    def test_missing_candidate_name_raises(self, valid_payload: dict) -> None:
        """TC-4.3: Missing required fields must raise ValidationError."""
        del valid_payload["candidate_name"]
        with pytest.raises(ValidationError):
            ATSDocumentPayload.model_validate(valid_payload)

    def test_empty_skills_list_raises(self, valid_payload: dict) -> None:
        valid_payload["skills"] = []
        with pytest.raises(ValidationError):
            ATSDocumentPayload.model_validate(valid_payload)

    def test_short_professional_summary_raises(self, valid_payload: dict) -> None:
        valid_payload["professional_summary"] = "Too short."
        with pytest.raises(ValidationError):
            ATSDocumentPayload.model_validate(valid_payload)

    def test_invalid_email_raises(self, valid_payload: dict) -> None:
        valid_payload["contact_info"]["email"] = "not-an-email"
        with pytest.raises(ValidationError):
            ATSDocumentPayload.model_validate(valid_payload)

    def test_empty_work_experience_raises(self, valid_payload: dict) -> None:
        valid_payload["work_experience"] = []
        with pytest.raises(ValidationError):
            ATSDocumentPayload.model_validate(valid_payload)


class TestExperienceBullet:
    def test_empty_tailored_bullet_raises(self) -> None:
        """The tailored field must never be empty or whitespace-only."""
        with pytest.raises(ValidationError):
            ExperienceBullet(original="Did something.", tailored="   ")

    def test_tailored_is_stripped(self) -> None:
        bullet = ExperienceBullet(original="Did something.", tailored="  Led the team.  ")
        assert bullet.tailored == "Led the team."


class TestWorkExperience:
    def test_empty_bullets_raises(self) -> None:
        with pytest.raises(ValidationError):
            WorkExperience(company="Acme", role="Dev", duration="2020", bullets=[])


class TestTaskStatusResponse:
    def test_processing_status(self) -> None:
        response = TaskStatusResponse(status="processing", progress=45)
        assert response.status == "processing"
        assert response.result is None

    def test_completed_status_with_result(self, valid_payload: dict) -> None:
        result = ATSDocumentPayload.model_validate(valid_payload)
        response = TaskStatusResponse(status="completed", progress=100, result=result)
        assert response.status == "completed"
        assert response.result is not None

    def test_progress_above_100_raises(self) -> None:
        with pytest.raises(ValidationError):
            TaskStatusResponse(status="processing", progress=101)
