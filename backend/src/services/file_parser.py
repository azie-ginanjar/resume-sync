"""
File Parser Service.

Handles extracting raw text from uploaded PDF and DOCX files.
"""

import io
import pdfplumber
import docx
from fastapi import UploadFile, HTTPException, status


class FileParserService:
    """Service to extract text from CV files."""

    @staticmethod
    async def extract_text(file: UploadFile) -> str:
        """
        Extracts text from the given UploadFile.
        Supports .pdf and .docx extensions.
        """
        file_bytes = await file.read()
        
        # Reset the file cursor so other middlewares/dependencies can read it if needed
        # (Though in our case we read it here and pass the text along)
        await file.seek(0)
        
        filename = (file.filename or "").lower()
        
        if filename.endswith(".pdf") or file.content_type == "application/pdf":
            return FileParserService._extract_from_pdf(file_bytes)
        elif filename.endswith(".docx") or file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            return FileParserService._extract_from_docx(file_bytes)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file format. Please upload a PDF or DOCX file."
            )

    @staticmethod
    def _extract_from_pdf(file_bytes: bytes) -> str:
        text_pages = []
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text_pages.append(extracted)
            return "\n".join(text_pages)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to parse PDF file: {str(e)}"
            )

    @staticmethod
    def _extract_from_docx(file_bytes: bytes) -> str:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to parse DOCX file: {str(e)}"
            )
