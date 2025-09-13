# Create README.md with comprehensive documentation
readme_content = '''# AI CLI Agent - Software Engineer Companion

A powerful, extensible AI command-line agent designed specifically for software engineers and developers. This agent combines the intelligence of modern LLMs with practical tools for file management, code execution, search capabilities, and more.

## 🚀 Features

- **Multi-LLM Support**: Works with Google Gemini, OpenAI GPT, Anthropic Claude, and more
- **Intelligent Tool Calling**: Automatically determines when and how to use tools
- **File Operations**: Read, write, edit, and manage files across various formats
- **Code Execution**: Run and validate code in multiple programming languages
- **Advanced Search**: Find files and search content with powerful grep-like functionality
- **Extensible Architecture**: Easy to add custom tools and capabilities
- **Interactive Mode**: Conversational interface for complex workflows
- **Verification System**: Built-in checks to ensure tool operations complete successfully
- **Comprehensive Logging**: Full audit trail of all operations

## 📋 Prerequisites

- Python 3.8 or higher
- API key for at least one LLM provider (Google, OpenAI, or Anthropic)

## 🛠️ Installation

1. **Clone or Download** the agent files to your desired directory

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Up Environment Variables**:
   ```bash
   cp .env.template .env
   # Edit .env file with your API keys
   ```

4. **Configure API Keys** in the `.env` file:
   ```bash
   # Choose at least one:
   GEMINI_API_KEY=your-gemini-api-key-here
   OPENAI_API_KEY=your-openai-api-key-here
   ANTHROPIC_API_KEY=your-anthropic-api-key-here
   ```

## 🎯 Quick Start

### Command Line Usage

```bash
# Single request
python main.py "Read the README.md file and summarize its contents"

# Interactive mode
python main.py --interactive

# List available tools
python main.py --list-tools
```

### Interactive Mode Examples

```bash
$ python main.py --interactive

🤖 AI CLI Agent - Interactive Mode
==================================

👤 You: Can you help me analyze the Python files in my project?

🤖 Assistant: I'll help you analyze the Python files in your project. Let me start by exploring the directory structure and finding all Python files.

{
    "tool_call": true,
    "tool_name": "list_files",
    "parameters": {
        "directory": ".",
        "pattern": "*.py"
    },
    "reasoning": "First, I need to see what Python files exist in the current directory"
}

# Tool execution results appear here...

👤 You: Now search for any TODO comments in these files

🤖 Assistant: I'll search for TODO comments across all Python files.

{
    "tool_call": true,
    "tool_name": "grep_content",
    "parameters": {
        "search_term": "TODO",
        "directory": ".",
        "file_pattern": "*.py",
        "ignore_case": true
    },
    "reasoning": "Searching for TODO comments to identify pending work items"
}
```

## 🔧 Available Tools

### File Operations
- `read_file` - Read contents of any file
- `write_file` - Write content to files with directory creation
- `edit_file` - Edit specific lines in files
- `create_directory` - Create directories recursively
- `delete_file` - Safely delete files and directories
- `list_files` - List and filter directory contents

### Search & Discovery
- `search_files` - Find files matching patterns
- `grep_content` - Search for content within files (like grep)
- `find_and_replace` - Find and replace text across files

### Code Execution
- `execute_code` - Run code in multiple languages (Python, JavaScript, Bash)
- `validate_syntax` - Check code syntax without execution
- `run_tests` - Execute tests with various frameworks
- `install_package` - Install packages for different languages

### Web & API (Extensible)
- `web_search` - Template for web search integration
- `scrape_webpage` - Template for web scraping
- `search_stackoverflow` - Template for Stack Overflow integration

## 💡 Usage Examples

### File Management
```bash
python main.py "Create a new Python file called 'data_processor.py' with a basic class structure"
```

### Code Analysis
```bash
python main.py "Analyze all Python files in the 'src' directory and identify potential code quality issues"
```

### Project Setup
```bash
python main.py "Set up a new FastAPI project structure with proper directory organization"
```

### Debugging
```bash
python main.py "Find all files containing the function 'process_data' and show me how it's being used"
```

### Code Execution
```bash
python main.py "Write a Python script to calculate Fibonacci numbers and test it"
```

## 🏗️ Architecture

### Core Components

1. **AIAgent**: Main orchestrator that manages the conversation flow
2. **ToolRegistry**: Dynamically discovers and loads tools from the `tools/` directory
3. **ResponseParser**: Parses LLM responses to identify and extract tool calls
4. **LLMInterface**: Manages connections to different LLM providers
5. **Tool System**: Modular tools that perform specific operations

### Tool Calling Flow

```
User Request → LLM Processing → Tool Call Detection → Tool Execution → Result Integration → Final Response
```

The agent can perform multiple iterations, chaining tool calls as needed to complete complex tasks.

## 🔌 Extending the Agent

### Adding New Tools

1. Create a new Python file in the `tools/` directory
2. Define functions with the `tool_` prefix
3. Include proper type hints and docstrings
4. The agent will automatically discover and load your tools

Example:
```python
# tools/my_custom_tool.py

def tool_analyze_logs(log_file: str, pattern: str = "ERROR") -> str:
    """Analyze log files for specific patterns."""
    # Your implementation here
    return "Analysis results..."
```

### Adding LLM Providers

Add new providers in the `prompts/systemprompt.json` configuration:

```json
{
  "model_preferences": [
    {
      "provider": "your_provider",
      "model": "your_model",
      "api_key_env": "YOUR_API_KEY"
    }
  ]
}
```

Then implement the provider interface in `main.py`.

## 📚 Configuration

### System Prompt Configuration (`prompts/systemprompt.json`)

The agent's behavior is controlled by a comprehensive system prompt that includes:

- **Core capabilities** and interaction principles
- **Tool calling protocol** with exact JSON format requirements
- **Response guidelines** for consistent output
- **Code quality standards** for development tasks
- **Model preferences** and API configurations

### Environment Variables

```bash
# LLM API Keys
GEMINI_API_KEY=your-key-here
OPENAI_API_KEY=your-key-here
ANTHROPIC_API_KEY=your-key-here

# Optional: Web search APIs
GOOGLE_SEARCH_API_KEY=your-key-here
GOOGLE_SEARCH_ENGINE_ID=your-id-here

# Optional: Database connections
DATABASE_URL=sqlite:///agent.db

# Optional: Logging level
LOG_LEVEL=INFO
```

## 🛡️ Security Considerations

- **Path Traversal Protection**: File operations validate paths to prevent access outside allowed directories
- **Code Execution Sandboxing**: Code execution tools run with timeout limits
- **API Key Management**: Sensitive credentials are managed through environment variables
- **Input Validation**: All tool parameters are validated before execution
- **Logging**: Comprehensive audit trail of all operations

## 🧪 Testing

### Run the Agent
```bash
# Test basic functionality
python main.py "List the files in the current directory"

# Test tool integration
python main.py --list-tools

# Debug mode
python main.py --debug "Your request here"
```

### Unit Tests
```bash
# Install pytest if not already installed
pip install pytest

# Run tests
pytest tests/ -v
```

## 📊 Logging and Monitoring

The agent provides comprehensive logging:

- **Agent Operations**: Request processing, tool calling, iterations
- **Tool Execution**: Detailed logs of all tool operations
- **Error Tracking**: Full stack traces for debugging
- **Performance Metrics**: Execution times and resource usage

Logs are written to both console and `agent.log` file.

## 🔍 Troubleshooting

### Common Issues

1. **"No LLM provider could be initialized"**
   - Check that at least one API key is set correctly
   - Verify the API key is valid and has sufficient quota

2. **"Tool 'xyz' not found"**
   - Ensure the tool file is in the `tools/` directory
   - Check that the function name starts with `tool_`

3. **"Permission denied" errors**
   - Check file system permissions
   - Run with appropriate user privileges

4. **Tool execution timeouts**
   - Increase timeout values in tool configurations
   - Break large operations into smaller chunks

### Debug Mode

Enable detailed logging:
```bash
python main.py --debug "your request"
```

This provides:
- Detailed tool execution logs
- LLM request/response information
- Error stack traces
- Performance timing

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Add New Tools**: Create tools for specific use cases
2. **Improve Documentation**: Help make the docs clearer
3. **Bug Reports**: Report issues with detailed reproduction steps
4. **Feature Requests**: Suggest new capabilities

### Development Setup

```bash
# Clone the repository
git clone <your-repo-url>

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8

# Run pre-commit hooks
pre-commit install
```

## 📖 Advanced Usage

### Batch Processing
```bash
# Process multiple files
python main.py "Analyze all Python files in the 'src' directory and generate a code quality report"
```

### Complex Workflows
```bash
# Multi-step project setup
python main.py "Create a new Django project with proper structure, virtual environment, and initial configuration"
```

### Integration with CI/CD
The agent can be integrated into CI/CD pipelines for automated code analysis, testing, and deployment tasks.

## 📄 License

This project is released under the MIT License. See the LICENSE file for details.

## 🙏 Acknowledgments

- Built with modern LLM APIs (Google Gemini, OpenAI, Anthropic)
- Inspired by the growing ecosystem of AI development tools
- Thanks to the open-source community for various Python libraries used

## 📞 Support

- **Documentation**: See `TOOLS_GUIDE.md` for detailed tool development
- **Issues**: Report bugs and request features through GitHub issues
- **Discussions**: Join community discussions for tips and best practices

---

**Happy Coding! 🚀**

*Transform your development workflow with AI-powered assistance.*
'''

# Save the README file
with open("README.md", "w") as f:
    f.write(readme_content)

print("Comprehensive README.md created successfully!")
print(f"File size: {len(readme_content)} characters")