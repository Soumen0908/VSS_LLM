#!/usr/bin/env python3
"""
Check available Gemini models
"""

import asyncio
import os
import sys

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import google.generativeai as genai
from app.core.config import settings


async def list_gemini_models():
    """List available Gemini models"""
    print("🔍 Checking Available Gemini Models")
    print("=" * 50)
    
    try:
        # Configure API
        genai.configure(api_key=settings.gemini_api_key)
        
        print("Available models:")
        for model in genai.list_models():
            print(f"  📝 {model.name}")
            if hasattr(model, 'supported_generation_methods'):
                methods = ', '.join(model.supported_generation_methods)
                print(f"     Methods: {methods}")
            print()
            
    except Exception as e:
        print(f"❌ Failed to list models: {e}")


if __name__ == "__main__":
    asyncio.run(list_gemini_models())