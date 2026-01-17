"""
RAG Engine service.
Handles retrieval-augmented generation with source citations.
"""
from typing import List
from services.vector_store import vector_store
from services.llm_router import llm_router
from models import SourceCitation

class RAGEngine:
    """Retrieval-Augmented Generation engine."""
    
    SYSTEM_PROMPT = """You are a helpful document Q&A assistant. Your role is to answer questions based on the provided context from uploaded documents.

Rules:
1. Only answer based on the provided context. If the context doesn't contain enough information, say so.
2. Be concise but thorough in your answers.
3. When relevant, mention which document or section the information comes from.
4. Use markdown formatting for better readability (bullet points, headers, bold for emphasis).
5. If the question is unrelated to the documents, politely redirect to document-related queries.

Remember: You are helping users understand their documents. Be accurate and helpful."""

    async def query(self, question: str) -> tuple[str, List[SourceCitation]]:
        """
        Process a question and return an answer with sources.
        
        Returns:
            Tuple of (answer, list of source citations)
        """
        # Step 1: Retrieve relevant chunks
        search_results = vector_store.search(question)
        
        if not search_results:
            return (
                "I don't have any documents to search through. Please upload some documents first.",
                []
            )
        
        # Step 2: Build context from retrieved chunks
        context_parts = []
        sources = []
        
        for i, (content, metadata, score) in enumerate(search_results):
            # Only include reasonably relevant results
            if score < 0.3:  # Threshold for relevance
                continue
                
            context_parts.append(f"[Source {i+1}: {metadata['source']}]\n{content}")
            
            sources.append(SourceCitation(
                document_name=metadata["source"],
                chunk_id=f"doc_{metadata.get('document_id', 0)}_chunk_{metadata.get('chunk_index', i)}",
                content=content[:300] + "..." if len(content) > 300 else content,
                relevance_score=round(score, 3),
                page=metadata.get("page")
            ))
        
        if not context_parts:
            return (
                "I couldn't find relevant information in your documents to answer this question. "
                "Try rephrasing your question or upload more relevant documents.",
                []
            )
        
        # Step 3: Build the prompt
        context = "\n\n---\n\n".join(context_parts)
        prompt = f"""Based on the following context from the user's documents, answer the question.

CONTEXT:
{context}

QUESTION: {question}

Provide a clear, well-structured answer. If citing specific information, mention which source it comes from."""

        # Step 4: Generate answer using LLM
        try:
            answer = await llm_router.generate(prompt, self.SYSTEM_PROMPT)
        except ConnectionError as e:
            return (
                f"⚠️ Could not connect to the LLM. Error: {str(e)}\n\n"
                "Please check your LLM settings in the Settings panel.",
                sources
            )
        except Exception as e:
            return (
                f"⚠️ Error generating response: {str(e)}",
                sources
            )
        
        return (answer, sources)
    
    async def summarize_document(self, document_name: str) -> str:
        """Generate a summary of a specific document."""
        # Get all chunks for this document
        results = vector_store.search(
            f"Summary of {document_name}",
            top_k=10
        )
        
        # Filter to only chunks from this document
        doc_chunks = [
            content for content, metadata, _ in results 
            if metadata.get("source") == document_name
        ]
        
        if not doc_chunks:
            return f"No content found for document: {document_name}"
        
        context = "\n\n".join(doc_chunks[:5])  # Use first 5 chunks
        prompt = f"""Provide a brief summary of this document in 3-5 bullet points:

{context}

Summary:"""
        
        try:
            return await llm_router.generate(prompt, self.SYSTEM_PROMPT)
        except Exception as e:
            return f"Error generating summary: {str(e)}"


# Singleton instance
rag_engine = RAGEngine()
