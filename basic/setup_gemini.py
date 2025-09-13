#!/usr/bin/env python3
"""
Gemini Setup Helper
Helps configure Gemini API for the AI CLI Agent.
"""

import os
import json
import getpass
from pathlib import Path

def setup_gemini_api():
    """Interactive setup for Gemini API"""
    
    print("🤖 Gemini API Setup for AI CLI Agent")
    print("=" * 50)
    
    # Check if API key already exists
    existing_key = os.getenv('GEMINI_API_KEY')
    if existing_key:
        print(f"✅ Found existing GEMINI_API_KEY environment variable")
        use_existing = input("Use existing API key? (y/n): ").lower().strip()
        if use_existing in ['y', 'yes']:
            return test_gemini_connection(existing_key)
    
    # Get API key from user
    print("\n📋 To use Gemini API, you need an API key from Google AI Studio:")
    print("1. Go to https://makersuite.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Copy the API key")
    print()
    
    api_key = getpass.getpass("🔑 Enter your Gemini API key (hidden): ").strip()
    
    if not api_key:
        print("❌ No API key provided. Exiting setup.")
        return False
    
    # Choose storage method
    print("\n💾 How would you like to store the API key?")
    print("1. Environment variable (recommended)")
    print("2. Configuration file (less secure)")
    print("3. Both")
    
    choice = input("Choose option (1-3): ").strip()
    
    config_dir = Path("config")
    config_dir.mkdir(exist_ok=True)
    
    if choice in ['1', '3']:
        # Set environment variable for current session
        os.environ['GEMINI_API_KEY'] = api_key
        
        # Provide instructions for permanent setup
        print("\n📝 To make the environment variable permanent:")
        print("   For bash/zsh: Add to ~/.bashrc or ~/.zshrc:")
        print(f"   export GEMINI_API_KEY='{api_key}'")
        print("   For Windows: Add to system environment variables")
        
    if choice in ['2', '3']:
        # Store in config file
        config_file = config_dir / "gemini_config.json"
        gemini_config = {
            "api_key": api_key,
            "model": "gemini-2.0-flash",
            "safety_settings": {
                "harassment": "BLOCK_MEDIUM_AND_ABOVE",
                "hate_speech": "BLOCK_MEDIUM_AND_ABOVE",
                "sexually_explicit": "BLOCK_MEDIUM_AND_ABOVE",
                "dangerous_content": "BLOCK_MEDIUM_AND_ABOVE"
            }
        }
        
        with open(config_file, 'w') as f:
            json.dump(gemini_config, f, indent=2)
        
        print(f"✅ API key saved to {config_file}")
        print("⚠️  Warning: Keep this file secure and don't commit it to version control!")
        
        # Create .gitignore entry
        gitignore_path = Path(".gitignore")
        gitignore_content = "\n# AI CLI Agent - API Keys\nconfig/gemini_config.json\n"
        
        if gitignore_path.exists():
            with open(gitignore_path, 'r') as f:
                existing_content = f.read()
            if "gemini_config.json" not in existing_content:
                with open(gitignore_path, 'a') as f:
                    f.write(gitignore_content)
        else:
            with open(gitignore_path, 'w') as f:
                f.write(gitignore_content)
        
        print("✅ Added gemini_config.json to .gitignore")
    
    # Test the connection
    return test_gemini_connection(api_key)

def test_gemini_connection(api_key: str) -> bool:
    """Test the Gemini API connection"""
    
    print("\n🔍 Testing Gemini API connection...")
    
    try:
        import google.generativeai as genai
        
        genai.configure(api_key=api_key)
        
        # Create a simple model instance
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Test with a simple prompt
        test_prompt = "Respond with exactly: 'Gemini API connection successful!'"
        response = model.generate_content(test_prompt)
        
        if response.candidates and response.candidates[0].content.parts:
            result = response.candidates[0].content.parts[0].text
            print(f"✅ Connection successful!")
            print(f"📝 Test response: {result}")
            return True
        else:
            print("❌ No response received from Gemini")
            return False
            
    except ImportError:
        print("❌ google-generativeai package not installed")
        print("📦 Install it with: pip install google-generativeai")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False

def configure_model_settings():
    """Configure advanced model settings"""
    
    print("\n⚙️  Configure Model Settings (optional)")
    print("Current model: gemini-2.0-flash")
    
    # Load existing config
    config_file = Path("config/llm_config.json")
    if config_file.exists():
        with open(config_file, 'r') as f:
            config = json.load(f)
    else:
        config = {
            "provider": "gemini",
            "model_name": "gemini-2.0-flash",
            "generation_config": {},
            "use_simulation": False
        }
    
    # Configure temperature
    current_temp = config["generation_config"].get("temperature", 0.1)
    print(f"\nTemperature controls randomness (0.0-1.0, current: {current_temp})")
    temp_input = input(f"New temperature (press Enter to keep {current_temp}): ").strip()
    if temp_input:
        try:
            config["generation_config"]["temperature"] = float(temp_input)
        except ValueError:
            print("Invalid temperature, keeping current value")
    
    # Configure max output tokens
    current_tokens = config["generation_config"].get("max_output_tokens", 4096)
    print(f"\nMax output tokens (current: {current_tokens})")
    tokens_input = input(f"New max tokens (press Enter to keep {current_tokens}): ").strip()
    if tokens_input:
        try:
            config["generation_config"]["max_output_tokens"] = int(tokens_input)
        except ValueError:
            print("Invalid token count, keeping current value")
    
    # Save updated config
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)
    
    print("✅ Model settings updated!")

def main():
    """Main setup function"""
    
    print("🚀 Starting Gemini setup...")
    
    # Create config directory
    config_dir = Path("config")
    config_dir.mkdir(exist_ok=True)
    
    # Setup API
    if setup_gemini_api():
        print("\n✅ Gemini API setup completed successfully!")
        
        # Ask about advanced settings
        advanced = input("\nConfigure advanced model settings? (y/n): ").lower().strip()
        if advanced in ['y', 'yes']:
            configure_model_settings()
        
        print("\n🎉 Setup complete! You can now use the AI CLI Agent with Gemini.")
        print("Run: python main.py --interactive")
        
    else:
        print("\n❌ Setup failed. Please check your API key and try again.")
        print("You can still use the agent in simulation mode.")

if __name__ == "__main__":
    main()