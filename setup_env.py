"""
Setup script to create .env file with OpenRouter API key.
"""

import os

def create_env_file():
    """Create .env file with OpenRouter configuration."""
    
    env_content = """# OpenRouter API Configuration
# Your OpenRouter API key for AI functionality
OPENAI_API_KEY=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

# OpenRouter API Base URL (required for OpenRouter)
OPENAI_API_BASE=https://openrouter.ai/api/v1

# Optional: Set your preferred model (OpenRouter supports many models)
# Popular options:
# OPENAI_MODEL=anthropic/claude-3.5-sonnet
# OPENAI_MODEL=openai/gpt-4o
# OPENAI_MODEL=meta-llama/llama-3.1-8b-instruct
# OPENAI_MODEL=google/gemini-pro-1.5

# Optional: Set maximum tokens for LLM responses
# OPENAI_MAX_TOKENS=2000
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("✅ .env file created successfully!")
        print("🔑 OpenRouter API key configured")
        print("🌐 Using OpenRouter API base URL")
        print("🤖 Default model: anthropic/claude-3.5-sonnet")
        print("\nYou can now use the AI Screen Bot with full AI functionality!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

if __name__ == "__main__":
    print("Setting up .env file with OpenRouter API key...")
    create_env_file()
