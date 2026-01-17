"""
Data models for the Doc Q&A RAG Agent.
Includes Pydantic models for API and SQLAlchemy models for database.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

from config import DB_PATH

# SQLAlchemy setup
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ==================== SQLAlchemy Models (Database) ====================

class DocumentDB(Base):
    """Database model for uploaded documents."""
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)
    chunk_count = Column(Integer, default=0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
class ChatSessionDB(Base):
    """Database model for chat sessions."""
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), default="New Chat")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = relationship("ChatMessageDB", back_populates="session", cascade="all, delete-orphan")

class ChatMessageDB(Base):
    """Database model for chat messages."""
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    sources = Column(Text, nullable=True)  # JSON string of source citations
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("ChatSessionDB", back_populates="messages")

# Create all tables
Base.metadata.create_all(bind=engine)

# ==================== Pydantic Models (API) ====================

class DocumentUploadResponse(BaseModel):
    """Response after document upload."""
    id: int
    filename: str
    file_type: str
    file_size: int
    chunk_count: int
    message: str

class DocumentInfo(BaseModel):
    """Document information for listing."""
    id: int
    filename: str
    original_name: str
    file_type: str
    file_size: int
    chunk_count: int
    uploaded_at: datetime
    
    class Config:
        from_attributes = True

class SourceCitation(BaseModel):
    """Source citation for answers."""
    document_name: str
    chunk_id: str
    content: str
    relevance_score: float
    page: Optional[int] = None

class ChatRequest(BaseModel):
    """Request for chat endpoint."""
    message: str
    session_id: Optional[int] = None

class ChatResponse(BaseModel):
    """Response from chat endpoint."""
    answer: str
    sources: list[SourceCitation]
    session_id: int

class ChatMessageInfo(BaseModel):
    """Chat message for session history."""
    id: int
    role: str
    content: str
    sources: Optional[list[SourceCitation]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatSessionInfo(BaseModel):
    """Chat session information."""
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    
    class Config:
        from_attributes = True

class ChatSessionDetail(BaseModel):
    """Detailed chat session with messages."""
    id: int
    title: str
    created_at: datetime
    messages: list[ChatMessageInfo]
    
    class Config:
        from_attributes = True

class LLMSettingsRequest(BaseModel):
    """Request to update LLM settings."""
    provider: str = Field(..., pattern="^(ollama|huggingface|openai)$")
    api_key: Optional[str] = None

class LLMSettingsResponse(BaseModel):
    """Current LLM settings."""
    provider: str
    model: str
    is_connected: bool
    error: Optional[str] = None

# Dependency for database session
def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
