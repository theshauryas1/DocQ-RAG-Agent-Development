"""
Chat history service.
Handles persistence of chat sessions and messages using SQLite.
"""
import json
from typing import List, Optional
from sqlalchemy.orm import Session
from models import (
    ChatSessionDB, ChatMessageDB, 
    ChatSessionInfo, ChatMessageInfo, ChatSessionDetail,
    SourceCitation, SessionLocal
)

class ChatHistoryService:
    """Manages chat sessions and message history."""
    
    def create_session(self, db: Session, title: str = "New Chat") -> ChatSessionDB:
        """Create a new chat session."""
        session = ChatSessionDB(title=title)
        db.add(session)
        db.commit()
        db.refresh(session)
        return session
    
    def get_session(self, db: Session, session_id: int) -> Optional[ChatSessionDB]:
        """Get a chat session by ID."""
        return db.query(ChatSessionDB).filter(ChatSessionDB.id == session_id).first()
    
    def get_all_sessions(self, db: Session) -> List[ChatSessionInfo]:
        """Get all chat sessions with message counts."""
        sessions = db.query(ChatSessionDB).order_by(ChatSessionDB.updated_at.desc()).all()
        
        result = []
        for session in sessions:
            message_count = db.query(ChatMessageDB).filter(
                ChatMessageDB.session_id == session.id
            ).count()
            
            result.append(ChatSessionInfo(
                id=session.id,
                title=session.title,
                created_at=session.created_at,
                updated_at=session.updated_at,
                message_count=message_count
            ))
        
        return result
    
    def get_session_messages(self, db: Session, session_id: int) -> Optional[ChatSessionDetail]:
        """Get a session with all its messages."""
        session = self.get_session(db, session_id)
        if not session:
            return None
        
        messages = db.query(ChatMessageDB).filter(
            ChatMessageDB.session_id == session_id
        ).order_by(ChatMessageDB.created_at).all()
        
        message_list = []
        for msg in messages:
            sources = None
            if msg.sources:
                try:
                    sources_data = json.loads(msg.sources)
                    sources = [SourceCitation(**s) for s in sources_data]
                except:
                    sources = None
            
            message_list.append(ChatMessageInfo(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                sources=sources,
                created_at=msg.created_at
            ))
        
        return ChatSessionDetail(
            id=session.id,
            title=session.title,
            created_at=session.created_at,
            messages=message_list
        )
    
    def add_message(
        self, 
        db: Session, 
        session_id: int, 
        role: str, 
        content: str,
        sources: Optional[List[SourceCitation]] = None
    ) -> ChatMessageDB:
        """Add a message to a session."""
        sources_json = None
        if sources:
            sources_json = json.dumps([s.model_dump() for s in sources])
        
        message = ChatMessageDB(
            session_id=session_id,
            role=role,
            content=content,
            sources=sources_json
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        
        # Update session title if this is the first user message
        if role == "user":
            session = self.get_session(db, session_id)
            if session and session.title == "New Chat":
                # Use first 50 chars of message as title
                new_title = content[:50] + "..." if len(content) > 50 else content
                session.title = new_title
                db.commit()
        
        return message
    
    def delete_session(self, db: Session, session_id: int) -> bool:
        """Delete a chat session and all its messages."""
        session = self.get_session(db, session_id)
        if not session:
            return False
        
        db.delete(session)
        db.commit()
        return True
    
    def update_session_title(self, db: Session, session_id: int, title: str) -> bool:
        """Update session title."""
        session = self.get_session(db, session_id)
        if not session:
            return False
        
        session.title = title
        db.commit()
        return True


# Singleton instance
chat_history_service = ChatHistoryService()
