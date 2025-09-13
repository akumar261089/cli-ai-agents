"""
File Reading Tool
Reads the contents of a specified file with encoding detection and error handling.
"""

import os
from pathlib import Path
import chardet
from typing import Dict, Any

tool = {
    "name": "read_file",
    "description": "Read the contents of a file with automatic encoding detection",
    "parameters": {
        "path": {
            "type": "string", 
            "description": "Path to the file to read",
            "required": True
        },
        "encoding": {
            "type": "string",
            "description": "Specific encoding to use (optional, auto-detects if not provided)",
            "required": False,
            "default": None
        },
        "max_size": {
            "type": "integer",
            "description": "Maximum file size to read in bytes (default: 10MB)",
            "required": False,
            "default": 10 * 1024 * 1024
        }
    }
}

def execute(path: str, encoding: str = None, max_size: int = 10 * 1024 * 1024) -> Dict[str, Any]:
    """
    Read file contents with automatic encoding detection and safety checks.
    
    Args:
        path: File path to read
        encoding: Specific encoding to use (optional)
        max_size: Maximum file size to read in bytes
    
    Returns:
        Dict with success status, content, and metadata
    """
    
    try:
        file_path = Path(path).resolve()
        
        # Security check - ensure file exists and is actually a file
        if not file_path.exists():
            return {
                "success": False,
                "error": f"File not found: {path}",
                "output": ""
            }
        
        if not file_path.is_file():
            return {
                "success": False, 
                "error": f"Path is not a file: {path}",
                "output": ""
            }
        
        # Check file size
        file_size = file_path.stat().st_size
        if file_size > max_size:
            return {
                "success": False,
                "error": f"File too large: {file_size} bytes (max: {max_size} bytes)",
                "output": f"File size: {file_size:,} bytes"
            }
        
        # Read file with encoding detection
        if encoding is None:
            # Detect encoding by reading a sample
            with open(file_path, 'rb') as f:
                raw_data = f.read(min(10000, file_size))  # Sample first 10KB
                detected = chardet.detect(raw_data)
                encoding = detected['encoding'] or 'utf-8'
        
        # Read the file
        with open(file_path, 'r', encoding=encoding, errors='replace') as f:
            content = f.read()
        
        # Prepare metadata
        metadata = {
            "file_path": str(file_path),
            "file_size": file_size,
            "encoding": encoding,
            "line_count": len(content.splitlines()),
            "char_count": len(content)
        }
        
        # Format output
        output = f"""📁 File: {file_path.name}
📍 Path: {file_path}
📊 Size: {file_size:,} bytes
🔤 Encoding: {encoding}
📝 Lines: {metadata['line_count']:,}
🔢 Characters: {metadata['char_count']:,}

{'='*50}
CONTENT:
{'='*50}
{content}
{'='*50}"""
        
        return {
            "success": True,
            "output": output,
            "content": content,
            "metadata": metadata
        }
        
    except UnicodeDecodeError as e:
        return {
            "success": False,
            "error": f"Encoding error reading file: {e}. Try specifying a different encoding.",
            "output": ""
        }
    except PermissionError:
        return {
            "success": False,
            "error": f"Permission denied reading file: {path}",
            "output": ""
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error reading file: {e}",
            "output": ""
        }