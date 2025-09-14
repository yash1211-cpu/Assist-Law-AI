import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key: {api_key[:10]}...")  # Show first 10 characters for security

if api_key:
    try:
        genai.configure(api_key=api_key)
        print("✅ API key configured successfully")
        
        # Try to list available models
        models = genai.list_models()
        print("✅ Connected to Gemini API")
        print("Available models:")
        for model in models:
            if 'generateContent' in model.supported_generation_methods:
                print(f" - {model.name}")
                
    except Exception as e:
        print(f"❌ Error: {e}")
else:
    print("❌ No API key found in .env file")