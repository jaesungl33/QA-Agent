from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.core.llm import Provider


class WorkspaceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    llm_provider: Optional[Provider] = Provider.OPENAI
    llm_model_name: Optional[str] = "gpt-4o-mini"


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    llm_provider: Optional[Provider] = None
    llm_model_name: Optional[str] = None


class WorkspaceOut(BaseModel):
    id: UUID
    owner_id: UUID
    name: str
    description: Optional[str]
    llm_provider: str
    llm_model_name: str
    created_at: datetime

    class Config:
        from_attributes = True

