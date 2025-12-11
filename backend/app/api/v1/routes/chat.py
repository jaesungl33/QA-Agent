from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.chat import ChatRequest, ChatResponse, ChatSource
from app.models.workspace import WorkspaceMember
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.models.user import User
from app.services.rag import workspace_chat_rag

router = APIRouter(prefix="/workspaces/{workspace_id}/chat", tags=["chat"])


async def check_workspace_access(
    workspace_id: UUID,
    user: User,
    db: AsyncSession
) -> None:
    from app.models.workspace import WorkspaceMember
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


@router.post("", response_model=ChatResponse)
async def chat(
    workspace_id: UUID,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Check access
    await check_workspace_access(workspace_id, current_user, db)
    
    # Get or create chat session
    session_id = chat_request.session_id
    if session_id:
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == session_id,
                ChatSession.workspace_id == workspace_id
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
    else:
        session = ChatSession(
            workspace_id=workspace_id,
            user_id=current_user.id
        )
        db.add(session)
        await db.flush()
        session_id = session.id
    
    # Save user message
    user_message = ChatMessage(
        session_id=session_id,
        role=MessageRole.USER,
        content=chat_request.message
    )
    db.add(user_message)
    await db.commit()
    
    # Get chat history
    result = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    messages = result.scalars().all()
    history = [
        {"role": msg.role.value, "content": msg.content}
        for msg in messages[:-1]  # Exclude the just-added user message
    ]
    
    # Call RAG service
    answer, sources_data = await workspace_chat_rag(
        workspace_id,
        chat_request.message,
        history,
        db
    )
    
    # Save assistant message
    assistant_message = ChatMessage(
        session_id=session_id,
        role=MessageRole.ASSISTANT,
        content=answer
    )
    db.add(assistant_message)
    await db.commit()
    
    # Format sources
    sources = [
        ChatSource(
            document_id=UUID(s["document_id"]),
            chunk_id=UUID(s["chunk_id"]),
            summary=s.get("summary")
        )
        for s in sources_data
    ]
    
    return ChatResponse(
        message=answer,
        session_id=session_id,
        sources=sources
    )

