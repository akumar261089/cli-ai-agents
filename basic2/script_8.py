# Create the comprehensive guide for adding more tools
tools_guide = '''# Guide: Adding New Tools to the AI CLI Agent

This guide explains how to extend the AI CLI Agent with additional tools and capabilities.

## Overview

The AI CLI Agent uses a modular tool system where each tool is a Python function that can be called by the LLM. Tools are automatically discovered and loaded from the `tools/` directory.

## Tool Structure

### Basic Tool Template

```python
"""
Your Tool Description
=====================

Brief description of what this tool does and its capabilities.
"""

import logging
from typing import Any, Optional, Dict, List

logger = logging.getLogger(__name__)


def tool_your_function_name(param1: str, param2: int = 10) -> str:
    """
    Brief description of what this function does.
    
    Args:
        param1 (str): Description of parameter 1
        param2 (int): Description of parameter 2 (default: 10)
    
    Returns:
        str: Description of what is returned
    """
    try:
        # Your tool logic here
        result = f"Processing {param1} with value {param2}"
        
        logger.info(f"Tool executed successfully: your_function_name")
        return result
        
    except Exception as e:
        error_msg = f"Error in your_function_name: {str(e)}"
        logger.error(error_msg)
        return error_msg
```

### Key Requirements

1. **Function Naming**: All tool functions must start with `tool_` prefix
2. **Type Hints**: Use proper type hints for all parameters and return values
3. **Docstrings**: Include comprehensive docstrings explaining the function
4. **Error Handling**: Always include proper error handling and logging
5. **Return Type**: Tools should always return a string (for LLM consumption)

## Examples of Different Tool Types

### 1. Simple Utility Tool

```python
def tool_calculate_hash(text: str, algorithm: str = "sha256") -> str:
    """Calculate hash of text using specified algorithm."""
    import hashlib
    
    try:
        if algorithm == "sha256":
            hash_obj = hashlib.sha256(text.encode())
        elif algorithm == "md5":
            hash_obj = hashlib.md5(text.encode())
        else:
            return f"Unsupported algorithm: {algorithm}"
        
        return f"Hash ({algorithm}): {hash_obj.hexdigest()}"
    except Exception as e:
        return f"Error calculating hash: {str(e)}"
```

### 2. API Integration Tool

```python
def tool_weather_info(city: str, api_key: Optional[str] = None) -> str:
    """Get weather information for a city."""
    import requests
    import os
    
    try:
        # Use environment variable if api_key not provided
        api_key = api_key or os.getenv("WEATHER_API_KEY")
        if not api_key:
            return "Error: Weather API key not found"
        
        url = f"http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if response.status_code == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            return f"Weather in {city}: {temp}°C, {desc}"
        else:
            return f"Error: {data.get('message', 'Unknown error')}"
            
    except Exception as e:
        return f"Error getting weather: {str(e)}"
```

### 3. Database Tool

```python
def tool_query_database(query: str, database_url: Optional[str] = None) -> str:
    """Execute SQL query on database."""
    import sqlite3
    import os
    
    try:
        db_url = database_url or os.getenv("DATABASE_URL", "agent.db")
        
        with sqlite3.connect(db_url) as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            
            if query.strip().upper().startswith("SELECT"):
                results = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                
                if results:
                    output = f"Query results ({len(results)} rows):\\n"
                    output += " | ".join(columns) + "\\n"
                    output += "-" * 50 + "\\n"
                    for row in results:
                        output += " | ".join(str(cell) for cell in row) + "\\n"
                    return output
                else:
                    return "Query executed successfully, no results returned"
            else:
                conn.commit()
                return f"Query executed successfully, {cursor.rowcount} rows affected"
                
    except Exception as e:
        return f"Database error: {str(e)}"
```

## Advanced Tool Features

### 1. Configuration Support

Tools can access configuration from environment variables or config files:

```python
import os
from pathlib import Path

def tool_with_config(param: str) -> str:
    """Tool that uses configuration."""
    
    # Environment variables
    api_key = os.getenv("YOUR_API_KEY")
    base_url = os.getenv("YOUR_BASE_URL", "https://api.default.com")
    
    # Config file
    config_path = Path("config/tool_config.json")
    if config_path.exists():
        import json
        with open(config_path) as f:
            config = json.load(f)
            # Use config values
    
    # Tool logic here...
```

### 2. Caching Support

```python
from functools import lru_cache
import pickle
from pathlib import Path

@lru_cache(maxsize=128)
def _cached_operation(param: str) -> str:
    """Expensive operation that benefits from caching."""
    # Expensive computation here
    return result

def tool_with_caching(param: str, use_cache: bool = True) -> str:
    """Tool with caching capabilities."""
    if use_cache:
        return _cached_operation(param)
    else:
        # Direct computation without cache
        pass
```

### 3. Progress Tracking

```python
def tool_long_operation(items: List[str], progress_callback: bool = False) -> str:
    """Tool that can report progress."""
    results = []
    total = len(items)
    
    for i, item in enumerate(items):
        # Process item
        result = process_item(item)
        results.append(result)
        
        if progress_callback and (i + 1) % 10 == 0:
            progress = (i + 1) / total * 100
            logger.info(f"Progress: {progress:.1f}% ({i+1}/{total})")
    
    return f"Processed {total} items successfully"
```

## Tool Categories and Examples

### File System Tools
- File operations (read, write, edit, delete)
- Directory management
- File searching and filtering
- Backup and archiving

### Development Tools
- Code execution and validation
- Testing frameworks integration
- Linting and formatting
- Git operations
- Package management

### Web and API Tools
- Web scraping
- REST API calls
- Web search integration
- Social media APIs
- Cloud services integration

### Data Processing Tools
- CSV/JSON processing
- Data analysis and statistics
- Image processing
- Text processing and NLP
- Database operations

### System Tools
- Process management
- System monitoring
- Network operations
- Environment management
- Log analysis

## Best Practices

### 1. Error Handling
Always include comprehensive error handling:

```python
def tool_example(param: str) -> str:
    try:
        # Main logic
        result = perform_operation(param)
        return f"Success: {result}"
    
    except ValueError as e:
        return f"Invalid input: {str(e)}"
    except ConnectionError as e:
        return f"Connection failed: {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error in tool_example: {str(e)}")
        return f"Unexpected error: {str(e)}"
```

### 2. Input Validation

```python
def tool_validate_input(email: str, age: int) -> str:
    # Validate email
    import re
    if not re.match(r'^[\\w\\.-]+@[\\w\\.-]+\\.\\w+$', email):
        return "Error: Invalid email format"
    
    # Validate age
    if not isinstance(age, int) or age < 0 or age > 150:
        return "Error: Age must be a valid integer between 0 and 150"
    
    # Process valid inputs
    return f"Valid inputs: {email}, {age}"
```

### 3. Security Considerations

```python
def tool_secure_operation(file_path: str) -> str:
    from pathlib import Path
    
    # Prevent path traversal attacks
    path = Path(file_path).resolve()
    allowed_dir = Path("allowed_directory").resolve()
    
    if not str(path).startswith(str(allowed_dir)):
        return "Error: Access to this path is not allowed"
    
    # Safe to proceed
    return "Operation completed safely"
```

### 4. Resource Management

```python
def tool_with_resources(file_path: str) -> str:
    import contextlib
    
    try:
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Process content
        result = process_content(content)
        
        return f"Processed {len(content)} characters"
        
    except Exception as e:
        return f"Error: {str(e)}"
    
    # File is automatically closed due to 'with' statement
```

## Testing Your Tools

### Unit Tests

Create tests for your tools in a `tests/` directory:

```python
# tests/test_your_tool.py
import pytest
from tools.your_tool import tool_your_function


def test_tool_basic_functionality():
    result = tool_your_function("test input")
    assert "expected output" in result


def test_tool_error_handling():
    result = tool_your_function("")
    assert "Error:" in result


def test_tool_with_mock():
    with patch('your_tool.external_dependency') as mock_dep:
        mock_dep.return_value = "mocked result"
        result = tool_your_function("input")
        assert "mocked result" in result
```

Run tests with:
```bash
pytest tests/test_your_tool.py -v
```

### Integration Testing

Test your tool with the actual agent:

```python
# Test script
from main import AIAgent

agent = AIAgent()
response = agent.process_request("Use your_function_name with 'test input'")
print(response)
```

## Deployment and Distribution

### 1. Package Structure
```
your_tool_package/
├── __init__.py
├── tool_implementation.py
├── config.json
├── requirements.txt
└── README.md
```

### 2. Installation Script
```python
# install_tool.py
import shutil
from pathlib import Path

def install_tool(package_path: str, agent_tools_dir: str = "tools"):
    """Install a tool package into the agent."""
    source = Path(package_path)
    target = Path(agent_tools_dir)
    
    if source.is_file():
        shutil.copy2(source, target)
    else:
        shutil.copytree(source, target / source.name)
    
    print(f"Tool installed: {source.name}")
```

## Community Tools

You can create and share tools with the community:

1. **Create a GitHub repository** for your tool
2. **Follow the naming convention**: `ai-agent-tool-{name}`
3. **Include comprehensive documentation**
4. **Add proper license and attribution**
5. **Test across different environments**

## Troubleshooting

### Common Issues

1. **Tool not loading**: Check function naming (must start with `tool_`)
2. **Import errors**: Ensure all dependencies are installed
3. **Permission errors**: Check file system permissions
4. **API failures**: Verify API keys and network connectivity
5. **Memory issues**: Implement proper resource cleanup

### Debug Mode

Enable debug logging to troubleshoot:

```bash
python main.py --debug "your request"
```

### Tool Registry Inspection

```python
from main import ToolRegistry

registry = ToolRegistry()
print("Available tools:", registry.list_tools())
print("Tool descriptions:", registry.get_tool_descriptions())
```

## Conclusion

The AI CLI Agent's tool system is designed to be highly extensible and easy to use. By following the patterns and best practices outlined in this guide, you can create powerful tools that enhance the agent's capabilities.

Remember to:
- Follow the naming conventions
- Include proper documentation
- Handle errors gracefully
- Test thoroughly
- Consider security implications
- Share useful tools with the community

Happy tool building! 🛠️
'''

# Save the tools guide
with open("TOOLS_GUIDE.md", "w") as f:
    f.write(tools_guide)

print("Comprehensive tools guide created successfully!")