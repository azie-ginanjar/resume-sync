"""
API Dependencies.

Contains reusable dependencies for route handlers, such as:
- Credit guard (T-2.5)
- File validation (T-2.6)
"""

from typing import Annotated

from fastapi import Depends, File, Form, Header, HTTPException, UploadFile, status

from src.core.dependencies import CreditRepoDep, SettingsDep
from src.domain.exceptions import InsufficientCreditsError


async def get_current_user_id(x_user_id: str = Header(..., description="User ID from Auth Token")) -> str:
    """Extracts the user ID from the request header (simulating auth)."""
    if not x_user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing X-User-Id header")
    return x_user_id


async def verify_and_deduct_credits(
    user_id: Annotated[str, Depends(get_current_user_id)],
    credit_repo: CreditRepoDep,
    settings: SettingsDep,
) -> str:
    """
    T-2.5: Credit Guard Middleware.
    Checks and deducts 1 credit transactionally.
    Returns the user_id if successful, raises 402 if insufficient.
    """
    try:
        await credit_repo.deduct_credit(user_id)
        return user_id
    except InsufficientCreditsError:
        if settings.develop_mode:
            # Auto-grant credits in development mode
            await credit_repo.add_credits(user_id, 10)
            await credit_repo.deduct_credit(user_id)
            return user_id
            
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Insufficient credits. Please purchase more.",
        )


async def validate_cv_file(
    cv_file: Annotated[UploadFile, File(description="Uploaded CV (PDF/DOCX)")],
) -> UploadFile:
    """
    T-2.6: File Validation Middleware.
    Validates that the uploaded file is a PDF or DOCX.
    """
    allowed_content_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ]
    if cv_file.content_type not in allowed_content_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only PDF and DOCX are allowed.",
        )
    return cv_file
