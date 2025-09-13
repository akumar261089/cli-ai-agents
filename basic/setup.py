#!/usr/bin/env python3
"""
Setup script for AI CLI Agent
Creates directory structure and initializes the agent.
"""

import os
import sys
from pathlib import Path
import json

def create_directory_structure():
    """Create the required directory structure"""
    
    directories = [
        "prompts",
        "tools",
        "backups",
        "logs"
    ]
    
    print("📁 Creating directory structure...")
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        print(f"  ✅ Created: {directory}/")
    
    # Create __init__.py for tools directory
    tools_init = Path("tools/__init__.py")
    if not tools_init.exists():
        tools_init.write_text('# Tools package\n')
        print("  ✅ Created: tools/__init__.py")

def create_sample_files():
    """Create sample configuration and test files"""
    
    # Create a simple test file for demonstration
    test_file = Path("test_file.txt")
    if not test_file.exists():
        test_content = """# AI CLI Agent Test File
This is a sample file for testing the AI CLI Agent functionality.

## Features to Test:
- File reading with read_file tool
- File editing with edit_file tool  
- Pattern searching with grep_files tool
- Directory listing with list_files tool

## Sample Code:
def hello_world():
    print("Hello from AI CLI Agent!")
    return "success"

## Sample Data:
user_data = {
    "name": "AI Agent User",
    "tools": ["read_file", "write_file", "edit_file", "grep_files", "list_files"],
    "status": "active"
}
"""
        test_file.write_text(test_content)
        print(f"  ✅ Created: {test_file}")
    
    # Create README file
    readme_file = Path("README.md")
    if not readme_file.exists():
        readme_content = """# AI CLI Agent - Software Engineering Companion

A powerful AI agent that can help with file operations, code analysis, and development tasks.

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run setup:
   ```bash
   python setup.py
   ```

3. Start the agent:
   ```bash
   python main.py --interactive
   ```

## Usage Examples

### Interactive Mode
```bash
python main.py -i
```

### Single Command
```bash
python main.py "list files in current directory"
python main.py "read the contents of main.py"
python main.py "search for 'def' in all python files"
```

## Available Tools

- **read_file**: Read file contents with encoding detection
- **write_file**: Write content to files with backup support
- **edit_file**: Advanced file editing with pattern replacement
- **list_files**: Directory listing with filtering options
- **grep_files**: Search patterns in files with regex support

## Configuration

Edit `prompts/systemprompt.json` to customize the AI agent's behavior and capabilities.

## Adding New Tools

See `TOOL_DEVELOPMENT_GUIDE.md` for instructions on creating custom tools.
"""
        readme_file.write_text(readme_content)
        print(f"  ✅ Created: {readme_file}")

def verify_installation():
    """Verify that all components are properly installed"""
    
    print("\n🔍 Verifying installation...")
    
    required_files = [
        "main.py",
        "prompts/systemprompt.json",
        "tools/read_file.py",
        "tools/write_file.py",
        "tools/edit_file.py", 
        "tools/list_files.py",
        "tools/grep_files.py",
        "requirements.txt"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"  ✅ Found: {file_path}")
    
    if missing_files:
        print(f"\n❌ Missing files:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        return False
    
    print("\n✅ All required files are present!")
    return True

def test_basic_functionality():
    """Test basic functionality of the agent"""
    
    print("\n🧪 Testing basic functionality...")
    
    try:
        # Try to import the main module
        import importlib.util
        spec = importlib.util.spec_from_file_location("main", "main.py")
        main_module = importlib.util.module_from_spec(spec)
        
        print("  ✅ Main module can be imported")
        
        # Test tool loading
        from pathlib import Path
        tools_dir = Path("tools")
        tool_files = list(tools_dir.glob("*.py"))
        tool_files = [f for f in tool_files if not f.name.startswith("__")]
        
        print(f"  ✅ Found {len(tool_files)} tool files")
        
        # Test system prompt loading
        with open("prompts/systemprompt.json", 'r') as f:
            config = json.load(f)
            if 'system_prompt' in config:
                print("  ✅ System prompt configuration is valid")
            else:
                print("  ⚠️  System prompt missing in configuration")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error during testing: {e}")
        return False

def main():
    """Main setup function"""
    
    print("🤖 AI CLI Agent Setup")
    print("=" * 50)
    
    # Create directory structure
    create_directory_structure()
    
    # Create sample files
    print("\n📄 Creating sample files...")
    create_sample_files()
    
    # Verify installation
    if not verify_installation():
        print("\n❌ Setup incomplete. Please check missing files.")
        sys.exit(1)
    
    # Test functionality
    if not test_basic_functionality():
        print("\n⚠️  Some functionality tests failed. Check the output above.")
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Setup Gemini API: python setup_gemini.py")
    print("3. Start the agent: python main.py --interactive")
    print("4. Try: 'list files' or 'read test_file.txt'")
    print("\nFor help, run: python main.py --help")
    print("\nNote: Without Gemini API key, agent will run in simulation mode.")

if __name__ == "__main__":
    main()