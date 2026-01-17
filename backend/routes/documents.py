"""
Document routes for the API.
Handles document upload, listing, and deletion.
"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from models import DocumentDB, DocumentInfo, DocumentUploadResponse, get_db
from services.document_processor import document_processor
from services.vector_store import vector_store
from config import settings, UPLOADS_DIR

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload and process a document."""
    
    # Validate file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file_ext} not supported. Allowed: {', '.join(settings.allowed_extensions)}"
        )
    
    # Read file content
    content = await file.read()
    
    # Validate file size
    if len(content) > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.max_file_size // (1024*1024)}MB"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOADS_DIR / unique_filename
    
    # Save file
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)
    
    try:
        # Process document
        chunks, metadata_list = document_processor.process_file(file_path)
        
        # Save to database
        doc = DocumentDB(
            filename=unique_filename,
            original_name=file.filename,
            file_type=file_ext[1:],  # Remove dot
            file_size=len(content),
            chunk_count=len(chunks)
        )
        db.add(doc)
        db.commit()
        db.refresh(doc)
        
        # Add to vector store
        vector_store.add_documents(chunks, metadata_list, doc.id)
        
        return DocumentUploadResponse(
            id=doc.id,
            filename=file.filename,
            file_type=doc.file_type,
            file_size=doc.file_size,
            chunk_count=doc.chunk_count,
            message=f"Successfully processed {file.filename} into {len(chunks)} chunks"
        )
        
    except Exception as e:
        # Clean up file on error
        if file_path.exists():
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@router.get("", response_model=list[DocumentInfo])
async def list_documents(db: Session = Depends(get_db)):
    """List all uploaded documents."""
    documents = db.query(DocumentDB).order_by(DocumentDB.uploaded_at.desc()).all()
    return [DocumentInfo.model_validate(doc) for doc in documents]


@router.delete("/{document_id}")
async def delete_document(document_id: int, db: Session = Depends(get_db)):
    """Delete a document and its chunks from the vector store."""
    
    # Find document
    doc = db.query(DocumentDB).filter(DocumentDB.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete from vector store
    chunks_deleted = vector_store.delete_document(document_id)
    
    # Delete file
    file_path = UPLOADS_DIR / doc.filename
    if file_path.exists():
        os.remove(file_path)
    
    # Delete from database
    db.delete(doc)
    db.commit()
    
    return {
        "message": f"Deleted {doc.original_name}",
        "chunks_removed": chunks_deleted
    }


@router.get("/stats")
async def get_document_stats(db: Session = Depends(get_db)):
    """Get document statistics."""
    total_docs = db.query(DocumentDB).count()
    total_chunks = vector_store.get_document_count()
    
    return {
        "total_documents": total_docs,
        "total_chunks": total_chunks
    }
