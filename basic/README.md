# AI CLI Agent - Software Engineering Companion

A powerful AI agent powered by Google's Gemini that can help with file operations, code analysis, and development tasks through natural language commands.

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project files
# Navigate to project directory

# Install dependencies
pip install -r requirements.txt

# Run initial setup
python setup.py
```

### 2. Gemini API Setup

```bash
# Interactive Gemini setup
python setup_gemini.py
```

**Or manual setup:**

1. Get API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Set environment variable:
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```
3. Or create `config/gemini_config.json`:
   ```json
   {
     "api_key": "your_api_key_here"
   }
   ```

### 3. Start Using

```bash
# Interactive mode
python main.py --interactive

# Single commands
python main.py "list all Python files in this project"
python main.py "read the contents of main.py"
python main.py "search for TODO comments in all files"
```

## 🤖 LLM Integration Details

### Where LLM Logic is Located

The LLM integration is in `main.py` in the `AIAgent` class:

1. **`_call_llm()`** method (lines ~180-220):

   - Handles actual Gemini API calls
   - Configures model parameters
   - Processes responses and errors

2. **`_load_llm_config()`** method (lines ~45-75):

   - Loads configuration from `config/llm_config.json`
   - Sets up model parameters and safety settings

3. **`process_request()`** method (lines ~300-400):
   - Builds context with system prompt and conversation history
   - Calls either `_call_llm()` or `_simulate_llm_response()` based on configuration
   - Handles multi-iteration processing

### LLM Response Flow

```
User Request → Build Context → Call Gemini API → Parse Response → Execute Tools → Iterate if needed
```

### Configuration Options

Edit `config/llm_config.json`:

```json
{
  "provider": "gemini",
  "model_name": "gemini-pro",
  "generation_config": {
    "temperature": 0.1,        // Creativity (0.0-1.0)
    "top_p": 0.95,            // Nucleus sampling
    "top_k": 40,              // Top-k sampling
    "max_output_tokens": 4096  // Response length limit
  },
  "use_simulation": false,     // true = use fallback simulation
  "safety_settings": [...]     // Content filtering settings
}
```

## 🛠️ Available Tools

### File Operations

- **read_file**: Read file contents with encoding detection
- **write_file**: Write content with automatic backups
- **edit_file**: Advanced editing with pattern replacement

### Directory Operations

- **list_files**: Detailed directory listing with filters
- **grep_files**: Search patterns in files with regex support

### Example Tool Usage (via Natural Language)

```bash
# The agent automatically converts these to tool calls:
"read main.py" → <tool:read_file path="main.py">
"list python files" → <tool:list_files filter_ext=".py" recursive="true">
"search for 'def' in all files" → <tool:grep_files pattern="def" recursive="true">
```

## 📖 Usage Examples

### Interactive Session

```
👤 You: analyze this Python project structure

🧠 Calling Gemini LLM...
🤖 Processing request: analyze this Python project structure

📝 Iteration 1
💬 Response: I'll analyze the Python project structure for you. Let me start by examining the directory layout and key files.

🔧 Executing tool: list_files with args: {'path': '.', 'recursive': True, 'filter_ext': '.py'}
✅ Tool output: [detailed file listing]

🔧 Executing tool: read_file with args: {'path': 'main.py'}
✅ Tool output: [file contents and analysis]

💬 Response: Based on my analysis, this is a well-structured AI CLI agent project with:
- Main entry point in main.py with proper argument parsing
- Modular tool system in tools/ directory
- Configuration management in config/
- Comprehensive documentation

✅ Task completed successfully!
```

### Single Commands

```bash
python main.py "find all TODO comments and list them with file locations"
python main.py "create a backup of all Python files"
python main.py "refactor the main.py file to improve error handling"
```

## 🔧 Extending with New Tools

### Adding Web Search Tool

Create `tools/web_search.py`:

```python
"""
Web Search Tool
Search the web using DuckDuckGo API
"""

import requests
from typing import Dict, Any

tool = {
    "name": "web_search",
    "description": "Search the web for information",
    "parameters": {
        "query": {
            "type": "string",
            "description": "Search query",
            "required": True
        }
    }
}

def execute(query: str) -> Dict[str, Any]:
    """Search the web"""
    try:
        # Implementation here
        return {
            "success": True,
            "output": f"Search results for: {query}",
            "metadata": {"results": []}
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "output": ""
        }
```

The agent will automatically load and use new tools!

## 🔍 How LLM Response Parsing Works

### Tool Call Detection

The agent looks for patterns like:

```
<tool:tool_name arg1="value1" arg2="value2">
```

In `_parse_llm_response()` method:

1. **Regex Pattern Matching**: Uses `r'<tool:(\w+)([^>]*)'` to find tool calls
2. **Argument Parsing**: Extracts key="value" pairs from tool calls
3. **Content Separation**: Removes tool calls from response to get natural language content
4. **Completion Detection**: Looks for phrases like "task completed", "finished"
5. **Verification Detection**: Identifies when user confirmation is needed

### Example LLM Response Processing

**Input from Gemini:**

```
I'll help you analyze the codebase. Let me start by listing the files.

<tool:list_files path="." recursive="true" filter_ext=".py">

After examining the structure, I'll read the main file to understand the architecture.

<tool:read_file path="main.py">

Based on the analysis, I can see this is a well-organized project. Task completed successfully!
```

**Parsed Result:**

```python
AgentResponse(
    content="I'll help you analyze the codebase. Let me start by listing the files.\n\nAfter examining the structure, I'll read the main file to understand the architecture.\n\nBased on the analysis, I can see this is a well-organized project.",
    tool_calls=[
        {'name': 'list_files', 'args': {'path': '.', 'recursive': 'true', 'filter_ext': '.py'}},
        {'name': 'read_file', 'args': {'path': 'main.py'}}
    ],
    is_complete=True,
    verification_needed=False
)
```

## 🔐 Security & Safety

### API Key Management

- Environment variables (recommended)
- Configuration files with .gitignore protection
- Interactive setup with hidden input

### Safety Settings

Gemini API includes content filtering:

```json
"safety_settings": [
  {
    "category": "HARM_CATEGORY_HARASSMENT",
    "threshold": "BLOCK_MEDIUM_AND_ABOVE"
  }
]
```

### File Operation Safety

- Automatic backups before modifications
- User verification for destructive operations
- Path validation and sandboxing

## 🎛️ Configuration Options

### LLM Configuration (`config/llm_config.json`)

```json
{
  "provider": "gemini",
  "model_name": "gemini-pro",           // or "gemini-pro-vision"
  "generation_config": {
    "temperature": 0.1,                 // Lower = more focused
    "top_p": 0.95,                     // Nucleus sampling
    "top_k": 40,                       // Top-k sampling
    "max_output_tokens": 4096,         // Response length
    "candidate_count": 1               // Number of responses
  },
  "use_simulation": false,             // Fallback mode
  "safety_settings": [...],            // Content filtering
  "api_settings": {
    "timeout": 30,                     // Request timeout
    "retry_count": 3,                  // Retry attempts
    "retry_delay": 1                   // Delay between retries
  }
}
```

### System Prompt (`prompts/systemprompt.json`)

Customize the AI's behavior, expertise, and communication style.

## 🧪 Testing & Debugging

### Test LLM Connection

```bash
python setup_gemini.py
```

### Simulation Mode (No API Key Required)

```bash
# Set in config/llm_config.json
"use_simulation": true

# Or remove GEMINI_API_KEY
unset GEMINI_API_KEY
python main.py -i
```

### Debug Mode

```bash
# Enable verbose logging
python main.py --debug "analyze this project"
```

## 🔄 Multi-Iteration Processing

The agent can take multiple iterations to complete complex tasks:

```
Iteration 1: "I need to analyze the codebase first"
→ Executes: list_files, read_file
→ Continues because task not complete

Iteration 2: "Now let me search for specific patterns"
→ Executes: grep_files
→ Continues with more analysis

Iteration 3: "Based on my analysis, here are the recommendations"
→ No tool calls, task marked complete
→ Process ends
```

Maximum iterations: 10 (configurable in `main.py`)

## 🚨 Troubleshooting

### Common Issues

**1. API Key Not Found**

```
❌ Error: GEMINI_API_KEY not found
```

Solution: Run `python setup_gemini.py` or set environment variable

**2. Import Error**

```
❌ Error: google-generativeai package not installed
```

Solution: `pip install google-generativeai`

**3. Tool Not Found**

```
❌ Unknown tool: web_search. Available tools: [...]
```

Solution: Ensure tool file exists in `tools/` directory with proper structure

**4. Permission Denied**

```
❌ Permission denied reading file: /restricted/file
```

Solution: Agent automatically handles this and suggests alternatives

### Logs and Debugging

Check logs in `logs/` directory:

- `agent.log`: General agent operations
- `llm.log`: LLM API calls and responses
- `tools.log`: Tool execution details

## 📈 Performance Tips

### Optimize for Speed

1. **Reduce Temperature**: Lower values = faster, more focused responses
2. **Limit Tokens**: Set appropriate `max_output_tokens`
3. **Use Specific Prompts**: Clear requests get better tool calls

### Optimize for Accuracy

1. **Increase Temperature**: Higher values = more creative solutions
2. **Add Context**: Reference specific files and requirements
3. **Use Iterations**: Let agent build understanding step by step

## 🤝 Contributing

### Adding New LLM Providers

Extend the `AIAgent` class to support other LLMs:

```python
def _call_openai(self, prompt: str) -> str:
    """Add OpenAI support"""
    # Implementation here
    pass

def _call_claude(self, prompt: str) -> str:
    """Add Anthropic Claude support"""
    # Implementation here
    pass
```

### Tool Development

See `TOOL_DEVELOPMENT_GUIDE.md` for comprehensive examples including:

- Web search integration
- Database operations
- API integrations
- Custom analysis tools

## 📚 Documentation

- `USAGE_EXAMPLES.md`: Comprehensive usage scenarios
- `TOOL_DEVELOPMENT_GUIDE.md`: Creating custom tools
- `prompts/systemprompt.json`: AI behavior configuration

## 🔗 API References

- [Google Gemini API](https://ai.google.dev/docs)
- [Google AI Studio](https://makersuite.google.com/)

## 📄 License

This project is open source. See LICENSE file for details.

---

**Ready to start?** Run `python setup.py` followed by `python setup_gemini.py` and then `python main.py -i` to begin!
