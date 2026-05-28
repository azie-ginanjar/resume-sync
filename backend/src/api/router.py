"""
Root API Router.

Aggregates all versioned sub-routers and exposes a single
router to be mounted in main.py under the /api/v1 prefix.
"""

from fastapi import APIRouter

# Import sub-routers (to be created in Phase 2)
from src.api.tailor import router as tailor_router
from src.api.webhooks import router as webhook_router

api_router = APIRouter()


@api_router.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """Simple health check endpoint."""
    return {"status": "ok"}


# Register sub-routers here once created in Phase 2:
api_router.include_router(tailor_router, prefix="/tailor", tags=["Tailor"])
api_router.include_router(webhook_router, prefix="/webhooks", tags=["Webhooks"])
