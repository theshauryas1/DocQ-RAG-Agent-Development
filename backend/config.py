"""
Configuration management for the Doc Q&A RAG Agent.
Handles environment variables, paths, and LLM provider settings.
"""
import os
from pathlib import Path
from typing import Literal
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma"
DB_PATH = DATA_DIR / "chat.db"

# Create directories if they don't exist
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)

# LLM Provider Types
LLMProvider = Literal["ollama", "huggingface", "openai"]

class LLMConfig(BaseModel):
    """LLM configuration settings."""
    provider: LLMProvider = "ollama"
    
    # Ollama settings (local)
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "mixtral:8x7b"
    
    # HuggingFace settings (free cloud)
    huggingface_api_key: str = os.getenv("HUGGINGFACE_API_KEY", "")
    huggingface_model: str = "mistralai/Mixtral-8x7B-Instruct-v0.1"
    
    # OpenAI settings (paid)
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = "gpt-4-turbo-preview"

class EmbeddingConfig(BaseModel):
    """Embedding model configuration."""
    model_name: str = "all-MiniLM-L6-v2"
    
class ChunkingConfig(BaseModel):
    """Document chunking settings."""
    chunk_size: int = 1000
    chunk_overlap: int = 200

class Settings(BaseModel):
    """Main application settings."""
    app_name: str = "DocQ - Document Q&A RAG Agent"
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Supported file types
    allowed_extensions: list[str] = [
        ".pdf", ".docx", ".txt", ".md", 
        ".csv", ".json", ".html"
    ]
    
    # Max file size (10MB)
    max_file_size: int = 10 * 1024 * 1024
    
    # RAG settings
    top_k_results: int = 5
    
    # Sub-configs
    llm: LLMConfig = LLMConfig()
    embedding: EmbeddingConfig = EmbeddingConfig()
    chunking: ChunkingConfig = ChunkingConfig()

# Global settings instance
settings = Settings()
