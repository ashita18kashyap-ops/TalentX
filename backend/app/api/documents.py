"""
Document upload endpoints (PDF, DOCX, TXT).
"""
import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, require_employee
from app.core.config import settings
from app.models.user import User
from app.schemas.document import DocumentUploadOut

router = APIRouter(prefix="/documents", tags=["documents"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_BYTES = settings.max_upload_mb * 1024 * 1024


def _extract_text(file_path: Path, content_type: str) -> str:
    """Extract text from an uploaded document."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix == ".docx":
        from docx import Document
        doc = Document(str(file_path))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    elif suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="replace")
    return ""


@router.post("/upload", response_model=DocumentUploadOut)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_employee),
):
    """Upload and parse a document (PDF/DOCX/TXT). Returns extracted text."""
    # Validate extension
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{suffix}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    # Read with size cap
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_upload_mb} MB limit",
        )

    # Save to disk
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_id = str(uuid.uuid4())
    safe_name = f"{file_id}_{Path(file.filename or 'upload').name}"
    file_path = upload_dir / safe_name
    file_path.write_bytes(content)

    # Extract text
    extracted_text = _extract_text(file_path, file.content_type or "")

    return DocumentUploadOut(
        id=file_id,
        filename=file.filename or "upload",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        extracted_text=extracted_text,
        is_demo=not bool(settings.llm_api_key),
    )