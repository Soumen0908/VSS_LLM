#!/usr/bin/env python3
"""
Simple verification script for LLM provider fallback functionality.
This script checks if the providers work correctly.
"""

import asyncio
import os
import sys

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.providers.factory import llm_factory
from app.providers.ollama_provider import OllamaProvider
from app.providers.gemini_provider import GeminiProvider


async def test_provider_availability():
    """Test provider availability"""
    print("🔍 Testing LLM Provider Availability")
    print("=" * 50)
    
    # Test Ollama
    print("Testing Ollama...")
    ollama = OllamaProvider()
    try:
        ollama_available = await ollama.is_available()
        print(f"Ollama Available: {'✅ Yes' if ollama_available else '❌ No'}")
        if not ollama_available:
            print(f"  ℹ️  Ollama URL: {ollama.base_url}")
            print(f"  ℹ️  Ollama Model: {ollama.model}")
    except Exception as e:
        print(f"❌ Ollama test failed with error: {e}")
        ollama_available = False
    
    # Test Gemini
    print("\nTesting Gemini...")
    gemini = GeminiProvider()
    try:
        print(f"  ℹ️  Gemini API Key: {'Set' if gemini.api_key and gemini.api_key != 'your-gemini-api-key-here' else 'Not Set'}")
        print(f"  ℹ️  Gemini Model: {gemini.model_name}")
        
        gemini_available = await gemini.is_available()
        print(f"Gemini Available: {'✅ Yes' if gemini_available else '❌ No'}")
        
        if not gemini_available:
            # Try to get more specific error info
            if not gemini.api_key or gemini.api_key == "your-gemini-api-key-here":
                print("  ❌ API key not configured properly")
            else:
                print("  ❌ API test call failed - check API key validity, model name, or network connection")
                
    except Exception as e:
        print(f"❌ Gemini test failed with error: {e}")
        print(f"  ℹ️  Error type: {type(e).__name__}")
        gemini_available = False
    
    print("\n" + "=" * 50)
    return ollama_available, gemini_available


async def test_factory():
    """Test the factory fallback mechanism"""
    print("🏭 Testing LLM Factory")
    print("=" * 50)
    
    try:
        print("Getting provider from factory...")
        provider = await llm_factory.get_provider()
        provider_name = provider.get_provider_name()
        print(f"Selected Provider: {provider_name}")
        
        # Test a simple message
        test_prompt = "Hello! Please respond with 'Hello from [your provider name]'"
        print(f"\nSending test message: {test_prompt}")
        
        response = await llm_factory.generate_response(test_prompt)
        print(f"Response: {response[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Factory test failed: {e}")
        print(f"  ℹ️  Error type: {type(e).__name__}")
        import traceback
        print("  📋 Full traceback:")
        traceback.print_exc()
        return False


async def main():
    """Main verification function"""
    print("🚀 LLM Provider Verification")
    print("=" * 50)
    
    # Test individual providers
    ollama_ok, gemini_ok = await test_provider_availability()
    
    print("\n")
    
    # Test factory
    factory_ok = await test_factory()
    
    print("\n" + "=" * 50)
    print("📊 Summary:")
    print(f"  Ollama: {'✅' if ollama_ok else '❌'}")
    print(f"  Gemini: {'✅' if gemini_ok else '❌'}")
    print(f"  Factory: {'✅' if factory_ok else '❌'}")
    
    if not ollama_ok and not gemini_ok:
        print("\n⚠️  Warning: No LLM providers are available!")
        print("   - For Ollama: Make sure Ollama is running with 'ollama serve' and the model is pulled")
        print("   - For Gemini: Set GEMINI_API_KEY in your .env file")
    elif not ollama_ok:
        print("\n✅ Gemini fallback is working! (Ollama not available)")
    elif not gemini_ok:
        print("\n✅ Ollama is working! (Gemini not configured)")
    else:
        print("\n✅ Both providers are available! Ollama will be used by default.")


if __name__ == "__main__":
    asyncio.run(main())