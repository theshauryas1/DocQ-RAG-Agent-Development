"""
Chat routes for the API.
Handles Q&A, sessions, and message history.
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from models import (
    ChatRequest, ChatResponse, ChatSessionInfo, ChatSessionDetail,
    get_db
)
from services.rag_engine import rag_engine
from services.chat_history import chat_history_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a question and get an AI-powered answer with sources."""
    
    # Get or create session
    if request.session_id:
        session = chat_history_service.get_session(db, request.session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = chat_history_service.create_session(db)
    
    # Save user message
    chat_history_service.add_message(
        db=db,
        session_id=session.id,
        role="user",
        content=request.message
    )
    
    # Generate answer using RAG
    answer, sources = await rag_engine.query(request.message)
    
    # Save assistant message
    chat_history_service.add_message(
        db=db,
        session_id=session.id,
        role="assistant",
        content=answer,
        sources=sources if sources else None
    )
    
    return ChatResponse(
        answer=answer,
        sources=sources,
        session_id=session.id
    )


@router.get("/sessions", response_model=list[ChatSessionInfo])
async def list_sessions(db: Session = Depends(get_db)):
    """List all chat sessions."""
    return chat_history_service.get_all_sessions(db)


@router.post("/sessions", response_model=ChatSessionInfo)
async def create_session(db: Session = Depends(get_db)):
    """Create a new chat session."""
    session = chat_history_service.create_session(db)
    return ChatSessionInfo(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=0
    )


@router.get("/sessions/{session_id}", response_model=ChatSessionDetail)
async def get_session(session_id: int, db: Session = Depends(get_db)):
    """Get a chat session with all messages."""
    session = chat_history_service.get_session_messages(db, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: int, db: Session = Depends(get_db)):
    """Delete a chat session."""
    success = chat_history_service.delete_session(db, session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Session deleted"}


@router.patch("/sessions/{session_id}")
async def update_session_title(
    session_id: int, 
    title: str,
    db: Session = Depends(get_db)
):
    """Update a session's title."""
    success = chat_history_service.update_session_title(db, session_id, title)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Title updated"}
