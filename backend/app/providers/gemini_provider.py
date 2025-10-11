import asyncio
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from app.providers.base import LLMProvider, LLMProviderError
from app.core.config import settings


class GeminiProvider(LLMProvider):
    """Google Gemini LLM provider implementation"""
    
    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        self.model = None
        self._initialized = False
    
    def _initialize_genai(self):
        """Initialize the Gemini API and model"""
        if not self._initialized and self.api_key:
            genai.configure(api_key=self.api_key)
            
            # Configure safety settings to be less restrictive for code assistance
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_ONLY_HIGH,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_ONLY_HIGH,
            }
            
            self.model = genai.GenerativeModel(
                model_name=self.model_name,
                safety_settings=safety_settings
            )
            self._initialized = True
    
    async def is_available(self) -> bool:
        """Check if Gemini API is available and configured"""
        try:
            if not self.api_key or self.api_key == "your-gemini-api-key-here":
                print(f"❌ Gemini: API key not configured (current: {self.api_key[:10] + '...' if self.api_key else 'None'})")
                return False
            
            print(f"🔍 Gemini: Initializing with model {self.model_name}")
            self._initialize_genai()
            
            if not self.model:
                print("❌ Gemini: Model initialization failed")
                return False
            
            # Try a simple API call to test availability
            print("🔍 Gemini: Testing API connection...")
            loop = asyncio.get_event_loop()
            test_response = await loop.run_in_executor(
                None, 
                self.model.generate_content, 
                "Hello"
            )
            
            if test_response and test_response.text:
                print("✅ Gemini: API test successful")
                return True
            else:
                print("❌ Gemini: API test returned empty response")
                return False
            
        except Exception as e:
            print(f"❌ Gemini availability check failed: {type(e).__name__}: {e}")
            return False
    
    async def generate_response(self, prompt: str) -> str:
        """Generate a response using Gemini"""
        try:
            if not self.api_key or self.api_key == "your-gemini-api-key-here":
                raise LLMProviderError("Gemini", "API key not configured")
            
            self._initialize_genai()
            
            if not self.model:
                raise LLMProviderError("Gemini", "Model not initialized")
            
            # Add context to make Gemini more helpful for development tasks
            enhanced_prompt = f"""You are PromptPilot, an AI-powered development assistant. You help developers with coding, debugging, architecture decisions, and technical questions.

{prompt}

Please provide a helpful and accurate response."""
            
            # Run the API call in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, 
                self.model.generate_content, 
                enhanced_prompt
            )
            
            if not response or not response.text:
                raise LLMProviderError("Gemini", "Empty response received")
            
            return response.text.strip()
            
        except Exception as e:
            if isinstance(e, LLMProviderError):
                raise
            raise LLMProviderError("Gemini", f"Failed to generate response: {str(e)}")
    
    def get_provider_name(self) -> str:
        """Get the provider name"""
        return f"Gemini ({self.model_name})"