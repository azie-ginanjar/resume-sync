"""
Pytest configuration and shared fixtures.

Fixtures defined here are available to all test modules automatically.
"""

import sys
from pathlib import Path

import sys
from pathlib import Path
import pytest

# Ensure the backend/src package is on the Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

@pytest.fixture
def valid_contact_info() -> dict:
    return {"email": "jane@example.com", "phone": "+1-800-555-0199", "location": "London, UK"}

@pytest.fixture
def valid_bullet() -> dict:
    return {
        "original": "Led a small team.",
        "tailored": "Directed a cross-functional team of 5 engineers to deliver a microservices platform.",
    }

@pytest.fixture
def valid_experience(valid_bullet: dict) -> dict:
    return {
        "company": "Acme Corp",
        "role": "Senior Engineer",
        "duration": "Jan 2020 – Dec 2023",
        "bullets": [valid_bullet],
    }

@pytest.fixture
def valid_cover_letter() -> dict:
    return {
        "greeting": "Dear Hiring Manager,",
        "opening_hook": "I am excited to apply for the Senior Engineer role.",
        "body_paragraphs": ["My experience in Python and distributed systems aligns perfectly."],
        "closing": "Sincerely, Jane Doe",
    }

@pytest.fixture
def valid_payload(valid_contact_info, valid_experience, valid_cover_letter) -> dict:
    return {
        "candidate_name": "Jane Doe",
        "contact_info": valid_contact_info,
        "professional_summary": "A highly motivated engineer with 8 years of experience in backend systems.",
        "skills": ["Python", "FastAPI", "Redis", "Docker"],
        "work_experience": [valid_experience],
        "cover_letter": valid_cover_letter,
    }

