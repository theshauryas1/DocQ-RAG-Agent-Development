"""
Vector store service using ChromaDB.
Handles document embedding storage and similarity search.
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
from config import CHROMA_DIR, settings

class VectorStore:
    """ChromaDB-based vector store for document embeddings."""
    
    def __init__(self):
        # Initialize ChromaDB with persistent storage
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(settings.embedding.model_name)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(
        self, 
        chunks: List[str], 
        metadata_list: List[dict],
        document_id: int
    ) -> int:
        """
        Add document chunks to the vector store.
        
        Returns:
            Number of chunks added
        """
        if not chunks:
            return 0
        
        # Generate embeddings
        embeddings = self.embedding_model.encode(chunks).tolist()
        
        # Create unique IDs for each chunk
        ids = [f"doc_{document_id}_chunk_{i}" for i in range(len(chunks))]
        
        # Add document_id to metadata
        for meta in metadata_list:
            meta["document_id"] = document_id
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadata_list
        )
        
        return len(chunks)
    
    def search(
        self, 
        query: str, 
        top_k: int = None
    ) -> List[Tuple[str, dict, float]]:
        """
        Search for similar documents.
        
        Returns:
            List of (content, metadata, score) tuples
        """
        if top_k is None:
            top_k = settings.top_k_results
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()
        
        # Search
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )
        
        # Format results
        formatted_results = []
        if results["documents"] and results["documents"][0]:
            for i in range(len(results["documents"][0])):
                content = results["documents"][0][i]
                metadata = results["metadatas"][0][i]
                # Convert distance to similarity score (cosine distance to similarity)
                distance = results["distances"][0][i]
                score = 1 - distance  # Convert distance to similarity
                formatted_results.append((content, metadata, score))
        
        return formatted_results
    
    def delete_document(self, document_id: int) -> int:
        """
        Delete all chunks for a document.
        
        Returns:
            Number of chunks deleted
        """
        # Get all chunk IDs for this document
        results = self.collection.get(
            where={"document_id": document_id},
            include=["metadatas"]
        )
        
        if not results["ids"]:
            return 0
        
        # Delete chunks
        self.collection.delete(ids=results["ids"])
        
        return len(results["ids"])
    
    def get_document_count(self) -> int:
        """Get total number of chunks in the store."""
        return self.collection.count()
    
    def clear_all(self):
        """Clear all documents from the store."""
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )


# Singleton instance
vector_store = VectorStore()
