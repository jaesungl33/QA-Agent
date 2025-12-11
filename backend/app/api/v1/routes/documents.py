from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from uuid import UUID
import os
import shutil
from pathlib import Path

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.schemas.document import DocumentOut, DocumentsUploadResponse
from app.models.workspace import WorkspaceMember
from app.models.document import Document, DocumentType, DocumentStatus
from app.models.user import User
from app.services.ingestion import ingest_documents_for_workspace
import asyncio

router = APIRouter(prefix="/workspaces/{workspace_id}/documents", tags=["documents"])


async def check_workspace_access(
    workspace_id: UUID,
    user: User,
    db: AsyncSession
) -> None:
    result = await db.execute(
        select(WorkspaceMember).where(
            WorkspaceMember.workspace_id == workspace_id,
            WorkspaceMember.user_id == user.id
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this workspace"
        )


@router.post("", response_model=DocumentsUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(
    workspace_id: UUID,
    files: List[UploadFile] = File(...),
    doc_type: str = Form("other"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Validate document type
    try:
        document_type = DocumentType(doc_type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document type: {doc_type}"
        )
    
    # Create upload directory if it doesn't exist
    upload_dir = Path(settings.UPLOAD_DIR) / str(workspace_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    created_documents = []
    
    for file in files:
        # Save file to disk
        file_path = upload_dir / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Create document record
        document = Document(
            workspace_id=workspace_id,
            filename=file.filename,
            type=document_type,
            storage_path=str(file_path),
            status=DocumentStatus.PROCESSING
        )
        db.add(document)
        await db.flush()
        created_documents.append(document)
    
    await db.commit()
    
    # Trigger background ingestion task
    # TODO: Create a new db session in the background task instead of reusing this one
    # For production, use a proper task queue (Celery, RQ, etc.)
    document_ids = [doc.id for doc in created_documents]
    asyncio.create_task(ingest_documents_for_workspace(workspace_id, document_ids, db))
    
    return DocumentsUploadResponse(
        documents=[DocumentOut.model_validate(doc) for doc in created_documents],
        message=f"Uploaded {len(created_documents)} document(s). Processing in background."
    )


@router.get("", response_model=List[DocumentOut])
async def list_documents(
    workspace_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Get documents
    result = await db.execute(
        select(Document).where(Document.workspace_id == workspace_id)
    )
    documents = result.scalars().all()
    return documents

