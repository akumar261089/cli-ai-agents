"""
File Writing Tool
Writes content to a specified file with backup and safety features.
"""

import os
from pathlib import Path
import shutil
from datetime import datetime
from typing import Dict, Any

tool = {
    "name": "write_file", 
    "description": "Write content to a file with optional backup creation",
    "parameters": {
        "path": {
            "type": "string",
            "description": "Path to the file to write",
            "required": True
        },
        "content": {
            "type": "string", 
            "description": "Content to write to the file",
            "required": True
        },
        "encoding": {
            "type": "string",
            "description": "File encoding (default: utf-8)",
            "required": False,
            "default": "utf-8"
        },
        "create_backup": {
            "type": "boolean",
            "description": "Create backup of existing file before overwriting",
            "required": False,
            "default": True
        },
        "create_dirs": {
            "type": "boolean", 
            "description": "Create parent directories if they don't exist",
            "required": False,
            "default": True
        }
    }
}

def execute(path: str, content: str, encoding: str = "utf-8", create_backup: bool = True, create_dirs: bool = True) -> Dict[str, Any]:
    """
    Write content to a file with safety features.
    
    Args:
        path: File path to write to
        content: Content to write
        encoding: File encoding
        create_backup: Whether to create backup of existing file
        create_dirs: Whether to create parent directories
    
    Returns:
        Dict with success status and operation details
    """
    
    try:
        file_path = Path(path).resolve()
        backup_path = None
        
        # Create parent directories if requested
        if create_dirs:
            file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create backup if file exists and backup is requested
        if file_path.exists() and create_backup:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = file_path.with_suffix(f".backup_{timestamp}{file_path.suffix}")
            shutil.copy2(file_path, backup_path)
        
        # Write the file
        with open(file_path, 'w', encoding=encoding) as f:
            f.write(content)
        
        # Verify write by reading back
        with open(file_path, 'r', encoding=encoding) as f:
            written_content = f.read()
        
        if written_content != content:
            return {
                "success": False,
                "error": "Write verification failed - content mismatch",
                "output": ""
            }
        
        # Prepare result
        file_size = file_path.stat().st_size
        line_count = len(content.splitlines())
        
        output_parts = [
            f"✅ Successfully wrote to: {file_path}",
            f"📊 File size: {file_size:,} bytes",
            f"📝 Lines written: {line_count:,}",
            f"🔤 Encoding: {encoding}"
        ]
        
        if backup_path:
            output_parts.append(f"💾 Backup created: {backup_path}")
        
        return {
            "success": True,
            "output": "\n".join(output_parts),
            "requires_verification": len(content) > 10000,  # Large files need verification
            "metadata": {
                "file_path": str(file_path),
                "file_size": file_size,
                "line_count": line_count,
                "backup_path": str(backup_path) if backup_path else None,
                "encoding": encoding
            }
        }
        
    except PermissionError:
        return {
            "success": False,
            "error": f"Permission denied writing to: {path}",
            "output": ""
        }
    except OSError as e:
        return {
            "success": False,
            "error": f"OS error writing file: {e}",
            "output": ""
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error writing file: {e}",
            "output": ""
        }