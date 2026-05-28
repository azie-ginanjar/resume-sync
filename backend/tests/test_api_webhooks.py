"""
Integration tests for the Webhooks API (T-2.7).

Validates:
- T-2.4: POST /api/v1/webhooks/lemonsqueezy (HMAC validation, credit addition)
"""

import hmac
import hashlib
import json
import pytest
from httpx import AsyncClient, ASGITransport

from src.main import app
from src.core.dependencies import get_credit_repository
from src.core.config import Settings, get_settings


# Use the same MockCreditRepository from test_api_tailor, or define a new mock here.
# For simplicity, we just define a minimal mock here.
class MockCreditRepositoryWebhooks:
    def __init__(self):
        self.balances = {}

    async def add_credits(self, user_id: str, amount: int) -> int:
        self.balances[user_id] = self.balances.get(user_id, 0) + amount
        return self.balances[user_id]


@pytest.fixture
def mock_credit_repo_webhooks():
    return MockCreditRepositoryWebhooks()


@pytest.fixture
def mock_settings():
    return Settings(webhook_secret="test_secret_key")


@pytest.fixture
def async_client_webhooks(mock_credit_repo_webhooks, mock_settings):
    app.dependency_overrides[get_credit_repository] = lambda: mock_credit_repo_webhooks
    app.dependency_overrides[get_settings] = lambda: mock_settings
    yield AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_lemonsqueezy_webhook_valid_signature(async_client_webhooks, mock_credit_repo_webhooks):
    """TC: Validate valid signature adds credits."""
    payload = {
        "meta": {
            "event_name": "order_created",
            "custom_data": {"user_id": "user-456"}
        },
        "data": {}
    }
    body = json.dumps(payload).encode()
    secret = b"test_secret_key"
    signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature": signature
    }
    
    response = await async_client_webhooks.post("/api/v1/webhooks/lemonsqueezy", content=body, headers=headers)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["status"] == "success"
    assert res_data["credits_added"] == 10
    assert mock_credit_repo_webhooks.balances["user-456"] == 10


@pytest.mark.asyncio
async def test_lemonsqueezy_webhook_invalid_signature(async_client_webhooks):
    """TC: Validate invalid signature returns 401."""
    payload = {
        "meta": {"event_name": "order_created"},
        "data": {}
    }
    body = json.dumps(payload).encode()
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature": "invalid_signature_hash"
    }
    
    response = await async_client_webhooks.post("/api/v1/webhooks/lemonsqueezy", content=body, headers=headers)
    assert response.status_code == 401
    assert "Invalid webhook signature" in response.json()["detail"]


@pytest.mark.asyncio
async def test_lemonsqueezy_webhook_ignored_event(async_client_webhooks):
    """TC: Validate non-order_created events are ignored."""
    payload = {
        "meta": {"event_name": "subscription_updated"},
        "data": {}
    }
    body = json.dumps(payload).encode()
    secret = b"test_secret_key"
    signature = hmac.new(secret, body, hashlib.sha256).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature": signature
    }
    
    response = await async_client_webhooks.post("/api/v1/webhooks/lemonsqueezy", content=body, headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "ignored"
