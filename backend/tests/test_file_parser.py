import pytest
from unittest.mock import patch, MagicMock
from fastapi import UploadFile, HTTPException

from src.services.file_parser import FileParserService

@pytest.mark.asyncio
async def test_extract_text_unsupported_format():
    # Mock UploadFile
    mock_file = MagicMock(spec=UploadFile)
    mock_file.filename = "test.txt"
    mock_file.content_type = "text/plain"
    
    with pytest.raises(HTTPException) as exc_info:
        await FileParserService.extract_text(mock_file)
        
    assert exc_info.value.status_code == 400
    assert "Unsupported file format" in exc_info.value.detail


@pytest.mark.asyncio
@patch("src.services.file_parser.pdfplumber.open")
async def test_extract_text_pdf(mock_pdf_open):
    # Setup mock PDF pages
    mock_page1 = MagicMock()
    mock_page1.extract_text.return_value = "Page 1 Content"
    mock_page2 = MagicMock()
    mock_page2.extract_text.return_value = "Page 2 Content"
    
    mock_pdf = MagicMock()
    mock_pdf.pages = [mock_page1, mock_page2]
    
    # Mock context manager
    mock_pdf_open.return_value.__enter__.return_value = mock_pdf
    
    # Mock UploadFile
    mock_file = MagicMock(spec=UploadFile)
    mock_file.filename = "resume.pdf"
    mock_file.content_type = "application/pdf"
    
    # Needs async mock for read/seek
    async def mock_read():
        return b"fake pdf bytes"
    
    async def mock_seek(offset):
        pass
        
    mock_file.read = mock_read
    mock_file.seek = mock_seek

    extracted = await FileParserService.extract_text(mock_file)
    
    assert extracted == "Page 1 Content\nPage 2 Content"
    mock_pdf_open.assert_called_once()


@pytest.mark.asyncio
@patch("src.services.file_parser.docx.Document")
async def test_extract_text_docx(mock_docx_document):
    # Setup mock Document paragraphs
    mock_p1 = MagicMock()
    mock_p1.text = "Paragraph 1"
    mock_p2 = MagicMock()
    mock_p2.text = "Paragraph 2"
    
    mock_doc_instance = MagicMock()
    mock_doc_instance.paragraphs = [mock_p1, mock_p2]
    mock_docx_document.return_value = mock_doc_instance
    
    # Mock UploadFile
    mock_file = MagicMock(spec=UploadFile)
    mock_file.filename = "resume.docx"
    mock_file.content_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    
    async def mock_read():
        return b"fake docx bytes"
        
    async def mock_seek(offset):
        pass
        
    mock_file.read = mock_read
    mock_file.seek = mock_seek

    extracted = await FileParserService.extract_text(mock_file)
    
    assert extracted == "Paragraph 1\nParagraph 2"
    mock_docx_document.assert_called_once()
