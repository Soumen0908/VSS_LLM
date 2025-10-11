import asyncio
import httpx
from langchain_community.llms import Ollama

from app.providers.base import LLMProvider, LLMProviderError
from app.core.config import settings


class OllamaProvider(LLMProvider):
    """Ollama LLM provider implementation"""
    
    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.llm = None
        self._initialized = False
    
    def _initialize_llm(self):
        """Initialize the Ollama LLM instance"""
        if not self._initialized:
            self.llm = Ollama(
                model=self.model,
                base_url=self.base_url,
                temperature=0.7,
                top_p=0.9,
            )
            self._initialized = True
    
    async def is_available(self) -> bool:
        """Check if Ollama is running and the model is available"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                # Check if Ollama is running
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code != 200:
                    return False
                
                # Check if our model is available
                models_data = response.json()
                available_models = [model["name"] for model in models_data.get("models", [])]
                
                # Check for exact match or partial match (llama3 should match llama3:latest)
                model_available = any(
                    self.model in model_name or model_name.startswith(self.model)
                    for model_name in available_models
                )
                
                return model_available
                
        except Exception as e:
            print(f"❌ Ollama availability check failed: {e}")
            return False
    
    async def generate_response(self, prompt: str) -> str:
        """Generate a response using Ollama"""
        try:
            self._initialize_llm()
            
            if not self.llm:
                raise LLMProviderError("Ollama", "LLM not initialized")
            
            # Run the synchronous LLM call in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(None, self.llm.invoke, prompt)
            
            return response.strip()
            
        except Exception as e:
            raise LLMProviderError("Ollama", f"Failed to generate response: {str(e)}")
    
    def get_provider_name(self) -> str:
        """Get the provider name"""
        return f"Ollama ({self.model})"