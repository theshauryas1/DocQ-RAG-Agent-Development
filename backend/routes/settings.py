"""
Settings routes for the API.
Handles LLM provider configuration.
"""
from fastapi import APIRouter, HTTPException
from models import LLMSettingsRequest, LLMSettingsResponse
from services.llm_router import llm_router
from config import settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/llm", response_model=LLMSettingsResponse)
async def get_llm_settings():
    """Get current LLM provider settings."""
    is_connected, error = await llm_router.test_connection()
    
    return LLMSettingsResponse(
        provider=settings.llm.provider,
        model=llm_router.get_current_model(),
        is_connected=is_connected,
        error=error
    )


@router.put("/llm", response_model=LLMSettingsResponse)
async def update_llm_settings(request: LLMSettingsRequest):
    """Update LLM provider settings."""
    
    # Validate provider
    if request.provider not in ["ollama", "huggingface", "openai"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid provider. Must be: ollama, huggingface, or openai"
        )
    
    # Check API key requirement
    if request.provider in ["huggingface", "openai"] and not request.api_key:
        # Check if we already have a key
        existing_key = (
            settings.llm.huggingface_api_key if request.provider == "huggingface"
            else settings.llm.openai_api_key
        )
        if not existing_key:
            raise HTTPException(
                status_code=400,
                detail=f"API key required for {request.provider}"
            )
    
    # Update provider
    llm_router.set_provider(request.provider, request.api_key)
    
    # Test connection
    is_connected, error = await llm_router.test_connection()
    
    return LLMSettingsResponse(
        provider=settings.llm.provider,
        model=llm_router.get_current_model(),
        is_connected=is_connected,
        error=error
    )


@router.get("/providers")
async def get_available_providers():
    """Get list of available LLM providers with their requirements."""
    return {
        "providers": [
            {
                "id": "ollama",
                "name": "Ollama (Local)",
                "description": "Run Mixtral 8x7B locally - Free & Private",
                "requires_api_key": False,
                "cost": "Free",
                "setup_url": "https://ollama.ai"
            },
            {
                "id": "huggingface",
                "name": "HuggingFace Inference API",
                "description": "Mixtral via HuggingFace cloud - Free",
                "requires_api_key": True,
                "cost": "Free",
                "setup_url": "https://huggingface.co/settings/tokens"
            },
            {
                "id": "openai",
                "name": "OpenAI",
                "description": "GPT-4 Turbo - Best quality",
                "requires_api_key": True,
                "cost": "~$0.01/query",
                "setup_url": "https://platform.openai.com/api-keys"
            }
        ]
    }
