"""
Directory Listing Tool
Lists files and directories with detailed information and filtering options.
"""

import os
from pathlib import Path
import stat
from datetime import datetime
from typing import Dict, Any, List

tool = {
    "name": "list_files",
    "description": "List files and directories with detailed information",
    "parameters": {
        "path": {
            "type": "string",
            "description": "Directory path to list (default: current directory)",
            "required": False,
            "default": "."
        },
        "recursive": {
            "type": "boolean",
            "description": "List files recursively",
            "required": False,
            "default": False
        },
        "show_hidden": {
            "type": "boolean",
            "description": "Show hidden files (starting with .)",
            "required": False,
            "default": False
        },
        "filter_ext": {
            "type": "string",
            "description": "Filter by file extension (e.g., '.py', '.js')",
            "required": False,
            "default": None
        },
        "sort_by": {
            "type": "string",
            "description": "Sort by: name, size, modified, type",
            "required": False,
            "default": "name"
        }
    }
}

def execute(path: str = ".", recursive: bool = False, show_hidden: bool = False, 
           filter_ext: str = None, sort_by: str = "name") -> Dict[str, Any]:
    """
    List directory contents with detailed information.
    
    Args:
        path: Directory path to list
        recursive: Whether to list recursively
        show_hidden: Whether to show hidden files
        filter_ext: File extension filter
        sort_by: Sort criteria (name, size, modified, type)
    
    Returns:
        Dict with success status and formatted file listing
    """
    
    try:
        dir_path = Path(path).resolve()
        
        if not dir_path.exists():
            return {
                "success": False,
                "error": f"Directory not found: {path}",
                "output": ""
            }
        
        if not dir_path.is_dir():
            return {
                "success": False,
                "error": f"Path is not a directory: {path}",
                "output": ""
            }
        
        # Collect files
        files = []
        
        if recursive:
            pattern = "**/*" if show_hidden else "**/[!.]*"
            for item in dir_path.glob(pattern):
                if item.is_file() and (show_hidden or not item.name.startswith('.')):
                    files.append(item)
        else:
            for item in dir_path.iterdir():
                if not show_hidden and item.name.startswith('.'):
                    continue
                files.append(item)
        
        # Filter by extension
        if filter_ext:
            if not filter_ext.startswith('.'):
                filter_ext = '.' + filter_ext
            files = [f for f in files if f.suffix.lower() == filter_ext.lower()]
        
        # Sort files
        if sort_by == "size":
            files.sort(key=lambda x: x.stat().st_size if x.is_file() else 0)
        elif sort_by == "modified":
            files.sort(key=lambda x: x.stat().st_mtime)
        elif sort_by == "type":
            files.sort(key=lambda x: (x.is_file(), x.suffix, x.name))
        else:  # name
            files.sort(key=lambda x: x.name.lower())
        
        # Format output
        output_lines = [
            f"📁 Directory: {dir_path}",
            f"📊 Total items: {len(files)}",
            "=" * 80
        ]
        
        if not files:
            output_lines.append("(No files found matching criteria)")
        else:
            # Add header
            output_lines.append(f"{'Type':<4} {'Name':<30} {'Size':<12} {'Modified':<20} {'Permissions'}")
            output_lines.append("-" * 80)
            
            total_size = 0
            dir_count = 0
            file_count = 0
            
            for item in files:
                try:
                    file_stat = item.stat()
                    
                    # File type
                    if item.is_dir():
                        file_type = "📁"
                        dir_count += 1
                    elif item.is_symlink():
                        file_type = "🔗"
                        file_count += 1
                    else:
                        file_type = "📄"
                        file_count += 1
                        total_size += file_stat.st_size
                    
                    # Name (truncate if too long)
                    name = item.name
                    if len(name) > 28:
                        name = name[:25] + "..."
                    
                    # Size
                    if item.is_file():
                        size = format_size(file_stat.st_size)
                    else:
                        size = "-"
                    
                    # Modified time
                    modified = datetime.fromtimestamp(file_stat.st_mtime).strftime("%Y-%m-%d %H:%M")
                    
                    # Permissions
                    permissions = stat.filemode(file_stat.st_mode)
                    
                    output_lines.append(f"{file_type:<4} {name:<30} {size:<12} {modified:<20} {permissions}")
                    
                except (OSError, PermissionError):
                    output_lines.append(f"❌   {item.name:<30} {'ERROR':<12} {'ACCESS DENIED':<20}")
            
            # Add summary
            output_lines.extend([
                "=" * 80,
                f"📊 Summary: {file_count} files, {dir_count} directories",
                f"💾 Total size: {format_size(total_size)}"
            ])
        
        return {
            "success": True,
            "output": "\n".join(output_lines),
            "metadata": {
                "directory": str(dir_path),
                "total_items": len(files),
                "file_count": sum(1 for f in files if f.is_file()),
                "dir_count": sum(1 for f in files if f.is_dir()),
                "filter_applied": filter_ext is not None,
                "recursive": recursive
            }
        }
        
    except PermissionError:
        return {
            "success": False,
            "error": f"Permission denied accessing directory: {path}",
            "output": ""
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error listing directory: {e}",
            "output": ""
        }

def format_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)
    
    while size >= 1024.0 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1
    
    return f"{size:.1f} {size_names[i]}"