from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.document import DocumentType, DocumentStatus


class DocumentOut(BaseModel):
    id: UUID
    workspace_id: UUID
    filename: str
    type: DocumentType
    storage_path: str
    status: DocumentStatus
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentsUploadResponse(BaseModel):
    documents: list[DocumentOut]
    message: str

