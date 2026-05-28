"""
Integration tests for the Tailor API (T-2.7).

Validates:
- T-2.1: POST /api/v1/tailor/generate
- T-2.2: GET /api/v1/tailor/status/{task_id}
- T-2.3: POST /api/v1/tailor/render-pdf
- T-2.5: Credit Guard
- T-2.6: File Validation
"""

import uuid
import pytest
from httpx import AsyncClient, ASGITransport

from src.main import app
from src.core.dependencies import get_task_repository, get_credit_repository
from src.domain.interfaces import TaskRepository, CreditRepository
from src.domain.models import TaskStatusResponse, ATSDocumentPayload
from src.domain.exceptions import InsufficientCreditsError


class MockTaskRepository(TaskRepository):
    def __init__(self):
        self.tasks = {}

    async def create_task(self, task_id: str) -> None:
        self.tasks[task_id] = {"status": "processing", "progress": 0}

    async def update_progress(self, task_id: str, progress: int) -> None:
        if task_id in self.tasks:
            self.tasks[task_id]["progress"] = progress

    async def complete_task(self, task_id: str, result: ATSDocumentPayload) -> None:
        if task_id in self.tasks:
            self.tasks[task_id] = {"status": "completed", "progress": 100, "result": result}

    async def fail_task(self, task_id: str, error: str) -> None:
        if task_id in self.tasks:
            self.tasks[task_id] = {"status": "failed", "error": error}

    async def get_task_status(self, task_id: str) -> TaskStatusResponse | None:
        task = self.tasks.get(task_id)
        if not task:
            return None
        return TaskStatusResponse(**task)


class MockCreditRepository(CreditRepository):
    def __init__(self, initial_balance=10):
        self.balances = {}
        self.default_balance = initial_balance

    async def get_balance(self, user_id: str) -> int:
        return self.balances.get(user_id, self.default_balance)

    async def deduct_credit(self, user_id: str) -> int:
        balance = self.balances.get(user_id, self.default_balance)
        if balance <= 0:
            raise InsufficientCreditsError(user_id)
        self.balances[user_id] = balance - 1
        return self.balances[user_id]

    async def add_credits(self, user_id: str, amount: int) -> int:
        balance = self.balances.get(user_id, self.default_balance)
        self.balances[user_id] = balance + amount
        return self.balances[user_id]


@pytest.fixture
def mock_task_repo():
    return MockTaskRepository()


@pytest.fixture
def mock_credit_repo():
    return MockCreditRepository()


@pytest.fixture
def async_client(mock_task_repo, mock_credit_repo):
    app.dependency_overrides[get_task_repository] = lambda: mock_task_repo
    app.dependency_overrides[get_credit_repository] = lambda: mock_credit_repo
    yield AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_generate_tailored_cv_success(async_client):
    """TC: Validate successful task generation with valid file and credits."""
    files = {
        "cv_file": ("resume.pdf", b"dummy pdf content", "application/pdf")
    }
    data = {
        "job_description": "We need a Python dev."
    }
    headers = {"X-User-Id": "user-123"}
    
    response = await async_client.post("/api/v1/tailor/generate", data=data, files=files, headers=headers)
    assert response.status_code == 202
    res_data = response.json()
    assert "task_id" in res_data
    assert res_data["status"] == "processing"


@pytest.mark.asyncio
async def test_generate_tailored_cv_insufficient_credits(async_client, mock_credit_repo):
    """TC: Ensure 402 is returned when credits are 0."""
    mock_credit_repo.balances["user-poor"] = 0
    files = {"cv_file": ("resume.pdf", b"dummy pdf content", "application/pdf")}
    data = {"job_description": "We need a Python dev."}
    headers = {"X-User-Id": "user-poor"}
    
    response = await async_client.post("/api/v1/tailor/generate", data=data, files=files, headers=headers)
    assert response.status_code == 402
    assert "Insufficient credits" in response.json()["detail"]


@pytest.mark.asyncio
async def test_generate_tailored_cv_invalid_file_type(async_client):
    """TC: Ensure 400 is returned for non-PDF/DOCX files."""
    files = {"cv_file": ("resume.txt", b"dummy content", "text/plain")}
    data = {"job_description": "We need a Python dev."}
    headers = {"X-User-Id": "user-123"}
    
    response = await async_client.post("/api/v1/tailor/generate", data=data, files=files, headers=headers)
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_task_status_found(async_client, mock_task_repo):
    """TC: Validate task status polling works."""
    task_id = "test-task"
    await mock_task_repo.create_task(task_id)
    await mock_task_repo.update_progress(task_id, 50)
    
    response = await async_client.get(f"/api/v1/tailor/status/{task_id}")
    assert response.status_code == 200
    assert response.json()["progress"] == 50
    assert response.json()["status"] == "processing"


@pytest.mark.asyncio
async def test_get_task_status_not_found(async_client):
    """TC: Validate 404 is returned for non-existent tasks."""
    response = await async_client.get("/api/v1/tailor/status/non-existent")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_render_pdf(async_client, valid_payload):
    """TC: Validate /render-pdf returns application/pdf."""
    response = await async_client.post("/api/v1/tailor/render-pdf", json=valid_payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-1.4")
