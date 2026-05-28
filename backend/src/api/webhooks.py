"""
Webhooks API Routes.

Handles incoming webhooks from external providers (e.g., LemonSqueezy).
"""

import hmac
import hashlib
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel, Field

from src.core.dependencies import CreditRepoDep, SettingsDep

router = APIRouter()


class WebhookPayload(BaseModel):
    """Basic structure of a webhook event (e.g., from LemonSqueezy)."""
    meta: dict = Field(..., description="Contains event name, custom data, etc.")
    data: dict = Field(..., description="Contains the actual payload data.")


async def verify_signature(
    request: Request,
    settings: SettingsDep,
    x_signature: Annotated[str, Header(alias="X-Signature")] = "",
) -> None:
    """
    T-2.4: Validate webhook signature using HMAC SHA256.
    Ensures the payload is genuinely from the payment provider.
    """
    # If the webhook secret is not configured (e.g. testing), we skip verification 
    # or handle accordingly. For security, it should always be verified in prod.
    # We assume 'webhook_secret' exists in settings.
    secret = getattr(settings, "webhook_secret", b"test_secret")
    if isinstance(secret, str):
        secret = secret.encode()

    body = await request.body()
    expected_signature = hmac.new(secret, body, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected_signature, x_signature):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )


@router.post(
    "/lemonsqueezy",
    status_code=status.HTTP_200_OK,
    summary="LemonSqueezy Webhook (T-2.4)",
    dependencies=[Depends(verify_signature)],
)
async def lemonsqueezy_webhook(
    payload: WebhookPayload,
    credit_repo: CreditRepoDep,
) -> dict:
    """
    T-2.4: Handle purchase events.
    Parses the event, extracts user_id, and adds credits to their balance.
    """
    event_name = payload.meta.get("event_name")
    
    if event_name == "order_created":
        # In a real LemonSqueezy payload, custom data is typically passed via meta.custom_data
        custom_data = payload.meta.get("custom_data", {})
        user_id = custom_data.get("user_id")
        
        if not user_id:
            # Skip if we can't identify the user (might be a test or disconnected purchase)
            return {"status": "skipped", "reason": "missing_user_id"}
        
        # Determine credits to add based on the product/variant purchased
        # For this prototype, we'll assume an order adds 10 credits.
        credits_to_add = 10
        await credit_repo.add_credits(user_id=user_id, amount=credits_to_add)
        return {"status": "success", "user_id": user_id, "credits_added": credits_to_add}

    return {"status": "ignored", "event": event_name}
