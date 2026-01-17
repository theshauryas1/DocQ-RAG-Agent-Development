"""
LLM Router service.
Unified interface for switching between Ollama, HuggingFace, and OpenAI.
"""
import httpx
from typing import Optional, Generator
from config import settings, LLMProvider

class LLMRouter:
    """Routes LLM requests to the configured provider."""
    
    def __init__(self):
        self.provider = settings.llm.provider
    
    def set_provider(self, provider: LLMProvider, api_key: Optional[str] = None):
        """Switch LLM provider."""
        settings.llm.provider = provider
        self.provider = provider
        
        if api_key:
            if provider == "huggingface":
                settings.llm.huggingface_api_key = api_key
            elif provider == "openai":
                settings.llm.openai_api_key = api_key
    
    async def generate(self, prompt: str, system_prompt: str = None) -> str:
        """Generate a response from the LLM."""
        if self.provider == "ollama":
            return await self._generate_ollama(prompt, system_prompt)
        elif self.provider == "huggingface":
            return await self._generate_huggingface(prompt, system_prompt)
        elif self.provider == "openai":
            return await self._generate_openai(prompt, system_prompt)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    async def _generate_ollama(self, prompt: str, system_prompt: str = None) -> str:
        """Generate using Ollama (local)."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(
                    f"{settings.llm.ollama_base_url}/api/chat",
                    json={
                        "model": settings.llm.ollama_model,
                        "messages": messages,
                        "stream": False
                    }
                )
                response.raise_for_status()
                data = response.json()
                return data["message"]["content"]
            except httpx.ConnectError:
                raise ConnectionError(
                    "Cannot connect to Ollama. Please ensure Ollama is running "
                    f"at {settings.llm.ollama_base_url}"
                )
            except Exception as e:
                raise RuntimeError(f"Ollama error: {str(e)}")
    
    async def _generate_huggingface(self, prompt: str, system_prompt: str = None) -> str:
        """Generate using HuggingFace Inference API (free cloud)."""
        if not settings.llm.huggingface_api_key:
            raise ValueError("HuggingFace API key not configured")
        
        # Format prompt for Mixtral instruction format
        full_prompt = ""
        if system_prompt:
            full_prompt = f"<s>[INST] {system_prompt}\n\n{prompt} [/INST]"
        else:
            full_prompt = f"<s>[INST] {prompt} [/INST]"
        
        api_url = f"https://api-inference.huggingface.co/models/{settings.llm.huggingface_model}"
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                response = await client.post(
                    api_url,
                    headers={"Authorization": f"Bearer {settings.llm.huggingface_api_key}"},
                    json={
                        "inputs": full_prompt,
                        "parameters": {
                            "max_new_tokens": 1024,
                            "temperature": 0.7,
                            "return_full_text": False
                        }
                    }
                )
                response.raise_for_status()
                data = response.json()
                
                if isinstance(data, list) and len(data) > 0:
                    return data[0].get("generated_text", "")
                return str(data)
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 401:
                    raise ValueError("Invalid HuggingFace API key")
                elif e.response.status_code == 503:
                    raise RuntimeError("Model is loading, please try again in a moment")
                raise RuntimeError(f"HuggingFace API error: {str(e)}")
            except Exception as e:
                raise RuntimeError(f"HuggingFace error: {str(e)}")
    
    async def _generate_openai(self, prompt: str, system_prompt: str = None) -> str:
        """Generate using OpenAI API (paid)."""
        if not settings.llm.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        from openai import AsyncOpenAI
        
        client = AsyncOpenAI(api_key=settings.llm.openai_api_key)
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = await client.chat.completions.create(
                model=settings.llm.openai_model,
                messages=messages,
                temperature=0.7,
                max_tokens=1024
            )
            return response.choices[0].message.content
        except Exception as e:
            error_msg = str(e)
            if "authentication" in error_msg.lower() or "api_key" in error_msg.lower():
                raise ValueError("Invalid OpenAI API key")
            raise RuntimeError(f"OpenAI error: {error_msg}")
    
    async def test_connection(self) -> tuple[bool, Optional[str]]:
        """
        Test connection to the current provider.
        
        Returns:
            Tuple of (is_connected, error_message)
        """
        try:
            response = await self.generate("Say 'OK' if you can hear me.", "You are a helpful assistant.")
            return (True, None)
        except Exception as e:
            return (False, str(e))
    
    def get_current_model(self) -> str:
        """Get the current model name based on provider."""
        if self.provider == "ollama":
            return settings.llm.ollama_model
        elif self.provider == "huggingface":
            return settings.llm.huggingface_model.split("/")[-1]
        elif self.provider == "openai":
            return settings.llm.openai_model
        return "Unknown"


# Singleton instance
llm_router = LLMRouter()
