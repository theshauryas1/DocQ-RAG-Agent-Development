"""
Document processing service.
Handles parsing of various document types and chunking for RAG.
"""
import os
import json
from pathlib import Path
from typing import List, Tuple
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import settings, UPLOADS_DIR

class DocumentProcessor:
    """Processes documents into chunks for vector storage."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunking.chunk_size,
            chunk_overlap=settings.chunking.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
    
    def process_file(self, file_path: Path) -> Tuple[List[str], List[dict]]:
        """
        Process a file and return chunks with metadata.
        
        Returns:
            Tuple of (chunks, metadata_list)
        """
        extension = file_path.suffix.lower()
        
        # Extract text based on file type
        if extension == ".pdf":
            text = self._extract_pdf(file_path)
        elif extension == ".docx":
            text = self._extract_docx(file_path)
        elif extension in [".txt", ".md"]:
            text = self._extract_text(file_path)
        elif extension == ".csv":
            text = self._extract_csv(file_path)
        elif extension == ".json":
            text = self._extract_json(file_path)
        elif extension == ".html":
            text = self._extract_html(file_path)
        else:
            raise ValueError(f"Unsupported file type: {extension}")
        
        # Split into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create metadata for each chunk
        metadata_list = [
            {
                "source": file_path.name,
                "chunk_index": i,
                "total_chunks": len(chunks),
                "file_type": extension[1:]  # Remove the dot
            }
            for i in range(len(chunks))
        ]
        
        return chunks, metadata_list
    
    def _extract_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(file_path))
            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text() or ""
                if page_text:
                    text_parts.append(f"[Page {page_num}]\n{page_text}")
            return "\n\n".join(text_parts)
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
    
    def _extract_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            from docx import Document
            doc = Document(str(file_path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n\n".join(paragraphs)
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")
    
    def _extract_text(self, file_path: Path) -> str:
        """Extract text from plain text or markdown file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as f:
                return f.read()
    
    def _extract_csv(self, file_path: Path) -> str:
        """Extract text from CSV file."""
        try:
            import pandas as pd
            df = pd.read_csv(file_path)
            # Convert to readable format
            lines = []
            lines.append(f"Columns: {', '.join(df.columns.tolist())}")
            lines.append(f"Total Rows: {len(df)}")
            lines.append("\nData:")
            for idx, row in df.iterrows():
                row_text = " | ".join([f"{col}: {val}" for col, val in row.items()])
                lines.append(row_text)
            return "\n".join(lines)
        except Exception as e:
            raise ValueError(f"Error reading CSV: {str(e)}")
    
    def _extract_json(self, file_path: Path) -> str:
        """Extract text from JSON file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return self._json_to_text(data)
        except Exception as e:
            raise ValueError(f"Error reading JSON: {str(e)}")
    
    def _json_to_text(self, data, prefix: str = "") -> str:
        """Recursively convert JSON to readable text."""
        lines = []
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    lines.append(f"{prefix}{key}:")
                    lines.append(self._json_to_text(value, prefix + "  "))
                else:
                    lines.append(f"{prefix}{key}: {value}")
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, (dict, list)):
                    lines.append(f"{prefix}Item {i + 1}:")
                    lines.append(self._json_to_text(item, prefix + "  "))
                else:
                    lines.append(f"{prefix}- {item}")
        else:
            lines.append(f"{prefix}{data}")
        return "\n".join(lines)
    
    def _extract_html(self, file_path: Path) -> str:
        """Extract text from HTML file."""
        try:
            from bs4 import BeautifulSoup
            with open(file_path, "r", encoding="utf-8") as f:
                soup = BeautifulSoup(f.read(), "html.parser")
            
            # Remove script and style elements
            for element in soup(["script", "style", "nav", "footer", "header"]):
                element.decompose()
            
            # Get text
            text = soup.get_text(separator="\n")
            
            # Clean up whitespace
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            return "\n".join(lines)
        except Exception as e:
            raise ValueError(f"Error reading HTML: {str(e)}")


# Singleton instance
document_processor = DocumentProcessor()
