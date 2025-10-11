#!/usr/bin/env python3
"""
PromptPilot Backend Startup Script
"""

import asyncio
import subprocess
import sys
import os
from pathlib import Path

def check_ollama():
    """Check if Ollama is running and has the required model"""
    try:
        import requests
        from app.core.config import settings
        
        response = requests.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            required_model = settings.ollama_model
            if required_model in model_names:
                print(f"✅ Ollama is running with {required_model} model")
                return True
            else:
                print(f"❌ Ollama is running but {required_model} model not found")
                print(f"Available models: {', '.join(model_names)}")
                print(f"Run: ollama pull {required_model}")
                return False
        else:
            print("❌ Ollama is not responding")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        print("Make sure Ollama is running: ollama serve")
        return False

def check_gemini():
    """Check if Gemini API is available and configured"""
    try:
        from app.core.config import settings
        
        if not settings.gemini_api_key or settings.gemini_api_key == "your-gemini-api-key-here":
            print("❌ Gemini API key not configured")
            return False
        
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        
        # Try to create a model instance
        model = genai.GenerativeModel(settings.gemini_model)
        
        # Test with a simple call
        test_response = model.generate_content("Hello")
        if test_response and test_response.text:
            print(f"✅ Gemini is available with {settings.gemini_model} model")
            return True
        else:
            print("❌ Gemini test call failed")
            return False
            
    except Exception as e:
        print(f"❌ Cannot connect to Gemini: {e}")
        print("Check your GEMINI_API_KEY in the .env file")
        return False

def check_mongodb():
    """Check if MongoDB is accessible"""
    try:
        from motor.motor_asyncio import AsyncIOMotorClient
        import asyncio
        from app.core.config import settings
        
        async def test_connection():
            client = AsyncIOMotorClient(settings.mongodb_url)
            await client.admin.command('ping')
            client.close()
            return True
        
        result = asyncio.run(test_connection())
        if result:
            print("✅ MongoDB is accessible")
            return True
    except Exception as e:
        print(f"❌ Cannot connect to MongoDB: {e}")
        print("Make sure MongoDB is running")
        return False

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def main():
    """Main startup function"""
    print("🚀 PromptPilot Backend Startup")
    print("=" * 40)
    
    # Check if we're in the right directory
    if not Path("requirements.txt").exists():
        print("❌ Please run this script from the backend directory")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check external services
    print("\n🔍 Checking external services...")
    
    mongodb_ok = check_mongodb()
    ollama_ok = check_ollama()
    gemini_ok = check_gemini()
    
    # MongoDB is required, but we need at least one LLM provider
    if not mongodb_ok:
        print("\n❌ MongoDB is required but not available")
        print("Please fix MongoDB connection and try again")
        sys.exit(1)
    
    if not ollama_ok and not gemini_ok:
        print("\n❌ No LLM providers are available")
        print("Please ensure either:")
        print("  - Ollama is running with the required model, OR")
        print("  - Gemini API key is configured in .env file")
        sys.exit(1)
    
    # Show which providers are available
    print(f"\n✅ Available LLM providers:")
    if gemini_ok:
        print("  🤖 Gemini (Primary)")
    if ollama_ok:
        print("  🦙 Ollama (Fallback)" if gemini_ok else "  🦙 Ollama (Primary)")
    
    print("\n✅ Services are ready!")
    print("\n🚀 Starting PromptPilot Backend...")
    print("API will be available at: http://localhost:8000")
    print("API docs will be available at: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop the server")
    
    # Start the FastAPI server
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down PromptPilot Backend...")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
