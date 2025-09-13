# Create the core tools that the agent can use

# File operations tool
file_operations_tool = '''"""
File Operations Tool for AI Agent
=================================

Provides comprehensive file system operations including reading, writing,
editing, and managing files and directories.
"""

import os
import shutil
from pathlib import Path
from typing import Optional, List, Dict, Any
import json
import logging

logger = logging.getLogger(__name__)


def tool_read_file(file_path: str, encoding: str = "utf-8") -> str:
    """
    Read the contents of a file.
    
    Args:
        file_path (str): Path to the file to read
        encoding (str): File encoding (default: utf-8)
    
    Returns:
        str: File contents or error message
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return f"Error: File '{file_path}' does not exist"
        
        if not path.is_file():
            return f"Error: '{file_path}' is not a file"
        
        with open(path, 'r', encoding=encoding) as f:
            content = f.read()
        
        logger.info(f"Successfully read file: {file_path}")
        return f"File content from '{file_path}':\\n{content}"
    
    except PermissionError:
        return f"Error: Permission denied reading file '{file_path}'"
    except UnicodeDecodeError:
        return f"Error: Unable to decode file '{file_path}' with encoding '{encoding}'"
    except Exception as e:
        return f"Error reading file '{file_path}': {str(e)}"


def tool_write_file(file_path: str, content: str, encoding: str = "utf-8", create_dirs: bool = True) -> str:
    """
    Write content to a file.
    
    Args:
        file_path (str): Path to the file to write
        content (str): Content to write to the file
        encoding (str): File encoding (default: utf-8)
        create_dirs (bool): Create parent directories if they don't exist
    
    Returns:
        str: Success message or error message
    """
    try:
        path = Path(file_path)
        
        if create_dirs:
            path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding=encoding) as f:
            f.write(content)
        
        logger.info(f"Successfully wrote to file: {file_path}")
        return f"Successfully wrote {len(content)} characters to '{file_path}'"
    
    except PermissionError:
        return f"Error: Permission denied writing to file '{file_path}'"
    except Exception as e:
        return f"Error writing to file '{file_path}': {str(e)}"


def tool_edit_file(file_path: str, line_number: int, new_content: str, encoding: str = "utf-8") -> str:
    """
    Edit a specific line in a file.
    
    Args:
        file_path (str): Path to the file to edit
        line_number (int): Line number to edit (1-based)
        new_content (str): New content for the line
        encoding (str): File encoding (default: utf-8)
    
    Returns:
        str: Success message or error message
    """
    try:
        path = Path(file_path)
        if not path.exists():
            return f"Error: File '{file_path}' does not exist"
        
        # Read all lines
        with open(path, 'r', encoding=encoding) as f:
            lines = f.readlines()
        
        if line_number < 1 or line_number > len(lines):
            return f"Error: Line number {line_number} is out of range (file has {len(lines)} lines)"
        
        # Update the specific line
        lines[line_number - 1] = new_content + '\\n' if not new_content.endswith('\\n') else new_content
        
        # Write back to file
        with open(path, 'w', encoding=encoding) as f:
            f.writelines(lines)
        
        logger.info(f"Successfully edited line {line_number} in file: {file_path}")
        return f"Successfully edited line {line_number} in '{file_path}'"
    
    except Exception as e:
        return f"Error editing file '{file_path}': {str(e)}"


def tool_create_directory(dir_path: str) -> str:
    """
    Create a directory (and parent directories if needed).
    
    Args:
        dir_path (str): Path to the directory to create
    
    Returns:
        str: Success message or error message
    """
    try:
        path = Path(dir_path)
        path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Successfully created directory: {dir_path}")
        return f"Successfully created directory '{dir_path}'"
    
    except PermissionError:
        return f"Error: Permission denied creating directory '{dir_path}'"
    except Exception as e:
        return f"Error creating directory '{dir_path}': {str(e)}"


def tool_delete_file(file_path: str, confirm: bool = False) -> str:
    """
    Delete a file or directory.
    
    Args:
        file_path (str): Path to the file or directory to delete
        confirm (bool): Confirmation flag to prevent accidental deletion
    
    Returns:
        str: Success message or error message
    """
    if not confirm:
        return f"Error: Deletion requires confirmation. Set confirm=True to delete '{file_path}'"
    
    try:
        path = Path(file_path)
        if not path.exists():
            return f"Error: '{file_path}' does not exist"
        
        if path.is_file():
            path.unlink()
            logger.info(f"Successfully deleted file: {file_path}")
            return f"Successfully deleted file '{file_path}'"
        elif path.is_dir():
            shutil.rmtree(path)
            logger.info(f"Successfully deleted directory: {file_path}")
            return f"Successfully deleted directory '{file_path}'"
        else:
            return f"Error: '{file_path}' is neither a file nor directory"
    
    except PermissionError:
        return f"Error: Permission denied deleting '{file_path}'"
    except Exception as e:
        return f"Error deleting '{file_path}': {str(e)}"


def tool_list_files(directory: str = ".", pattern: str = "*", include_hidden: bool = False) -> str:
    """
    List files and directories in a given path.
    
    Args:
        directory (str): Directory to list (default: current directory)
        pattern (str): Pattern to match files (default: all files)
        include_hidden (bool): Include hidden files/directories
    
    Returns:
        str: List of files and directories
    """
    try:
        path = Path(directory)
        if not path.exists():
            return f"Error: Directory '{directory}' does not exist"
        
        if not path.is_dir():
            return f"Error: '{directory}' is not a directory"
        
        items = []
        for item in path.glob(pattern):
            if not include_hidden and item.name.startswith('.'):
                continue
            
            if item.is_dir():
                items.append(f"📁 {item.name}/")
            else:
                size = item.stat().st_size
                items.append(f"📄 {item.name} ({size} bytes)")
        
        items.sort()
        
        result = f"Contents of '{directory}':\\n"
        result += "\\n".join(items) if items else "Directory is empty"
        
        logger.info(f"Listed {len(items)} items in directory: {directory}")
        return result
    
    except PermissionError:
        return f"Error: Permission denied accessing directory '{directory}'"
    except Exception as e:
        return f"Error listing directory '{directory}': {str(e)}"
'''

# Save the file operations tool
with open("tools/file_operations.py", "w") as f:
    f.write(file_operations_tool)

print("File operations tool created successfully!")