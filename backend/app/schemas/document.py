"""Document upload schemas."""
from typing import Optional
from pydantic import BaseModel


class DocumentUploadOut(BaseModel):
    id: str
    filename: str
    content_type: str
    size_bytes: int
    extracted_text: Optional[str] = None
    is_demo: bool = False