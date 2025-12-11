from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime
from uuid import UUID


class ChatSource(BaseModel):
    document_id: UUID
    chunk_id: UUID
    summary: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[UUID] = None


class ChatResponse(BaseModel):
    message: str
    session_id: UUID
    sources: list[ChatSource] = []

