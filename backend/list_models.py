import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def list_available_models():
    """List all available Gemini models"""
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        return
    
    genai.configure(api_key=api_key)
    
    print("=" * 60)
    print("🔍 AVAILABLE GEMINI MODELS")
    print("=" * 60)
    
    try:
        models = genai.list_models()
        
        print("\n📋 All Available Models:")
        print("-" * 60)
        
        embedding_models = []
        text_models = []
        
        for model in models:
            print(f"\n📌 Model: {model.name}")
            print(f"   Display Name: {model.display_name}")
            print(f"   Description: {model.description}")
            print(f"   Supported Methods: {model.supported_generation_methods}")
            
            # Categorize models
            if 'embed' in model.name.lower() or 'embedding' in model.name.lower():
                embedding_models.append(model.name)
            if 'generate' in model.supported_generation_methods:
                text_models.append(model.name)
        
        print("\n" + "=" * 60)
        print("✅ RECOMMENDED MODELS FOR YOUR CODE:")
        print("=" * 60)
        
        print("\n🎯 For Embeddings (use one of these):")
        for model in embedding_models[:3]:  # Show top 3
            print(f"   - {model}")
        
        print("\n🎯 For Text Generation (use one of these):")
        for model in text_models[:3]:  # Show top 3
            print(f"   - {model}")
        
        print("\n💡 Update your code with the correct model names from above!")
        
    except Exception as e:
        print(f"❌ Error listing models: {e}")

if __name__ == "__main__":
    list_available_models()