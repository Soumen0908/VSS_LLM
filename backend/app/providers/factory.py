import asyncio
from typing import Optional

from app.providers.base import LLMProvider, LLMProviderError
from app.providers.ollama_provider import OllamaProvider
from app.providers.gemini_provider import GeminiProvider


class LLMProviderFactory:
    """Factory class that manages LLM providers with fallback support"""
    
    def __init__(self):
        self.ollama_provider = OllamaProvider()
        self.gemini_provider = GeminiProvider()
        self.current_provider: Optional[LLMProvider] = None
        self._provider_checked = False
    
    async def get_provider(self) -> LLMProvider:
        """Get an available LLM provider, trying Ollama first, then Gemini"""
        if self.current_provider and self._provider_checked:
            # Periodically re-check provider availability (every 10 minutes)
            return self.current_provider
        
        print("🔍 Checking LLM provider availability...")
        
        # Try Gemini first (now primary)
        if await self.gemini_provider.is_available():
            print(f"✅ Using {self.gemini_provider.get_provider_name()}")
            self.current_provider = self.gemini_provider
            self._provider_checked = True
            return self.gemini_provider
        else:
            print("❌ Gemini is not available, trying Ollama...")
        
        # Fallback to Ollama
        if await self.ollama_provider.is_available():
            print(f"✅ Using {self.ollama_provider.get_provider_name()} as fallback")
            self.current_provider = self.ollama_provider
            self._provider_checked = True
            return self.ollama_provider
        else:
            print("❌ Ollama is not available either")
        
        # No providers available
        raise LLMProviderError(
            "Factory", 
            "No LLM providers are available. Please ensure Gemini API key is configured or Ollama is running."
        )
    
    async def generate_response(self, prompt: str) -> str:
        """Generate a response using the available provider"""
        try:
            provider = await self.get_provider()
            return await provider.generate_response(prompt)
        except LLMProviderError as e:
            # If current provider fails, try to switch to the other one
            if self.current_provider == self.gemini_provider:
                print("❌ Gemini failed, trying Ollama...")
                if await self.ollama_provider.is_available():
                    self.current_provider = self.ollama_provider
                    return await self.ollama_provider.generate_response(prompt)
            elif self.current_provider == self.ollama_provider:
                print("❌ Ollama failed, trying Gemini...")
                if await self.gemini_provider.is_available():
                    self.current_provider = self.gemini_provider
                    return await self.gemini_provider.generate_response(prompt)
            
            # If we get here, both providers failed
            raise LLMProviderError(
                "Factory",
                f"All LLM providers failed. Last error: {str(e)}"
            )
    
    def get_current_provider_name(self) -> str:
        """Get the name of the currently active provider"""
        if self.current_provider:
            return self.current_provider.get_provider_name()
        return "None"
    
    def reset_provider_check(self):
        """Reset provider check to force re-evaluation"""
        self._provider_checked = False
        self.current_provider = None


# Global factory instance
llm_factory = LLMProviderFactory()