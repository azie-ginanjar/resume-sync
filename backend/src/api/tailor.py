"""
Tailor API Routes.

Handles the core CV tailoring workflow:
- POST /generate (Upload CV, deduct credit, dispatch background job)
- GET /status/{task_id} (Poll for job completion)
- POST /render-pdf (Convert JSON payload to PDF)
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status, Query
from fastapi.responses import Response

from src.api.deps import validate_cv_file, verify_and_deduct_credits
from src.core.dependencies import TaskRepoDep
from src.domain.models import ATSDocumentPayload, TaskDispatchResponse, TaskStatusResponse
from src.services.file_parser import FileParserService
from src.services.pdf_generator import PDFGeneratorService

router = APIRouter()


@router.post(
    "/generate",
    response_model=TaskDispatchResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate tailored CV (T-2.1)",
)
async def generate_tailored_cv(
    job_description: Annotated[str, Form(description="Target Job Description")],
    cv_file: Annotated[UploadFile, Depends(validate_cv_file)],
    user_id: Annotated[str, Depends(verify_and_deduct_credits)],
    task_repo: TaskRepoDep,
) -> TaskDispatchResponse:
    """
    T-2.1: Entry point for CV Tailoring.
    Validates file (T-2.6), deducts credit (T-2.5), and creates a task.
    In a real system, it would also queue a Celery/RQ job here.
    """
    task_id = str(uuid.uuid4())
    
    # Initialize the task in Redis
    await task_repo.create_task(task_id)
    
    # Extract text synchronously
    cv_text = await FileParserService.extract_text(cv_file)
    
    # Dispatch task to the Redis queue for the CrewAI worker
    await task_repo.enqueue_task(task_id, cv_text, job_description)
    
    return TaskDispatchResponse(task_id=task_id)


@router.get(
    "/status/{task_id}",
    response_model=TaskStatusResponse,
    summary="Get task status (T-2.2)",
)
async def get_task_status(
    task_id: str,
    task_repo: TaskRepoDep,
) -> TaskStatusResponse:
    """
    T-2.2: Poll for task status.
    Returns processing progress or completed result.
    """
    task_status = await task_repo.get_task_status(task_id)
    if not task_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found."
        )
    return task_status


@router.post(
    "/render-pdf",
    summary="Render ATSDocumentPayload to PDF (T-2.3)",
    response_class=Response,
    responses={
        200: {
            "content": {"application/pdf": {}},
            "description": "Returns the generated PDF file.",
        }
    },
)
async def render_pdf(
    payload: ATSDocumentPayload,
    doc_type: str = Query("cv", enum=["cv", "cover_letter"], description="Document type to render"),
) -> Response:
    """
    T-2.3: Convert final JSON payload to a PDF.
    Expects a validated ATSDocumentPayload.
    """
    if doc_type == "cv":
        pdf_bytes = PDFGeneratorService.generate_cv_pdf(payload)
        filename = "tailored_cv.pdf"
    else:
        pdf_bytes = PDFGeneratorService.generate_cover_letter_pdf(payload)
        filename = "cover_letter.pdf"
        
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
