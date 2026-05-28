"""
Domain Models — Pydantic schemas for the CV Tailor system.

These are the strict data contracts shared across:
- API request/response validation
- CrewAI agent input/output enforcement
- PDF rendering pipeline inputs

Rule: No `Any` types. All fields must be explicitly typed.
"""

from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Annotated


# ============================================================
# Primitive Building Blocks
# ============================================================

class ExperienceBullet(BaseModel):
    """A single work experience bullet point, original and tailored."""
    original: str = Field(..., description="Original CV bullet point as written by the user.")
    tailored: str = Field(..., description="Rewritten bullet point aligned with the job description.")

    @field_validator("tailored")
    @classmethod
    def tailored_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Tailored bullet point must not be empty.")
        return v.strip()


class WorkExperience(BaseModel):
    """A single role at a company, with tailored bullet points."""
    company: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    duration: str = Field(..., description="e.g. 'Jan 2021 – Mar 2023'")
    bullets: list[ExperienceBullet] = Field(..., min_length=1)


class ContactInfo(BaseModel):
    """Structured contact information extracted from the CV."""
    email: EmailStr
    phone: str | None = None
    linkedin: str | None = None
    github: str | None = None
    location: str | None = None


class CoverLetter(BaseModel):
    """Structured cover letter with distinct narrative sections."""
    greeting: str = Field(..., description="e.g. 'Dear Hiring Manager,'")
    opening_hook: str = Field(..., description="A compelling first paragraph.")
    body_paragraphs: list[str] = Field(..., min_length=1)
    closing: str = Field(..., description="e.g. 'Sincerely, ...'")


class Education(BaseModel):
    degree: str = Field(..., min_length=1)
    university: str = Field(..., min_length=1)
    year: str = Field(..., description="e.g. '2019 - 2023'")

class Project(BaseModel):
    name: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)

class Certification(BaseModel):
    name: str = Field(..., min_length=1)
    year: str = Field(..., description="e.g. '2022'")

class Award(BaseModel):
    name: str = Field(..., min_length=1)
    year: str = Field(..., description="e.g. '2021'")

# ============================================================
# Root Payload — the contract between agents, API, and PDF pipeline
# ============================================================

class ATSDocumentPayload(BaseModel):
    """
    The canonical output schema of the CrewAI pipeline.

    This model is the single source of truth passed from:
      - The Copywriter Agent -> API status endpoint -> Frontend
      - The Frontend (after user edits) -> render-pdf endpoint
    """
    candidate_name: str = Field(..., min_length=1)
    contact_info: ContactInfo
    professional_summary: str = Field(..., min_length=20)
    skills: list[str] = Field(..., min_length=1)
    work_experience: list[WorkExperience] = Field(..., min_length=1)
    education: list[Education] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    awards: list[Award] = Field(default_factory=list)
    cover_letter: CoverLetter


# ============================================================
# API Response Wrappers
# ============================================================

class TaskDispatchResponse(BaseModel):
    """Response returned immediately after a task is queued."""
    task_id: str
    status: str = "processing"


class TaskStatusResponse(BaseModel):
    """Response from the polling status endpoint."""
    status: str  # "processing" | "completed" | "failed"
    progress: Annotated[int, Field(ge=0, le=100)] | None = None
    result: ATSDocumentPayload | None = None
    error: str | None = None
