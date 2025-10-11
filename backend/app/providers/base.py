from abc import ABC, abstractmethod
from typing import List


class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    async def is_available(self) -> bool:
        """Check if the LLM provider is available and ready to use"""
        pass
    
    @abstractmethod
    async def generate_response(self, prompt: str) -> str:
        """Generate a response to the given prompt"""
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Get the name of the provider"""
        pass


class LLMProviderError(Exception):
    """Exception raised when an LLM provider encounters an error"""
    
    def __init__(self, provider_name: str, message: str):
        self.provider_name = provider_name
        self.message = message
        super().__init__(f"{provider_name}: {message}")