"""
File Editing Tool
Advanced file editing with pattern-based replacements and line operations.
"""

import os
import re
from pathlib import Path
from datetime import datetime
import shutil
from typing import Dict, Any, List, Union

tool = {
    "name": "edit_file",
    "description": "Edit files with pattern replacement, line operations, and insertions",
    "parameters": {
        "path": {
            "type": "string",
            "description": "Path to the file to edit",
            "required": True
        },
        "operation": {
            "type": "string",
            "description": "Edit operation: replace, insert_after, insert_before, append, prepend, delete_lines",
            "required": True
        },
        "pattern": {
            "type": "string",
            "description": "Pattern to search for (for replace, insert_after, insert_before operations)",
            "required": False
        },
        "replacement": {
            "type": "string",
            "description": "Replacement text (for replace operation) or text to insert",
            "required": False
        },
        "line_number": {
            "type": "integer",
            "description": "Line number for line-based operations (1-indexed)",
            "required": False
        },
        "line_range": {
            "type": "string",
            "description": "Line range for delete_lines (e.g., '5-10' or '5')",
            "required": False
        },
        "create_backup": {
            "type": "boolean",
            "description": "Create backup before editing",
            "required": False,
            "default": True
        },
        "regex": {
            "type": "boolean",
            "description": "Treat pattern as regex",
            "required": False,
            "default": False
        },
        "ignore_case": {
            "type": "boolean",
            "description": "Case-insensitive pattern matching",
            "required": False,
            "default": False
        }
    }
}

def execute(path: str, operation: str, pattern: str = None, replacement: str = None,
           line_number: int = None, line_range: str = None, create_backup: bool = True,
           regex: bool = False, ignore_case: bool = False) -> Dict[str, Any]:
    """
    Edit a file using various operations.
    
    Args:
        path: File path to edit
        operation: Type of edit operation
        pattern: Search pattern
        replacement: Replacement or insertion text
        line_number: Line number for operations
        line_range: Line range for deletions
        create_backup: Create backup before editing
        regex: Use regex for pattern matching
        ignore_case: Case-insensitive matching
    
    Returns:
        Dict with edit results and metadata
    """
    
    try:
        file_path = Path(path).resolve()
        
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
        
        # Create backup if requested
        backup_path = None
        if create_backup:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = file_path.with_suffix(f".backup_{timestamp}{file_path.suffix}")
            shutil.copy2(file_path, backup_path)
        
        # Read original content
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            original_lines = f.readlines()
        
        original_content = ''.join(original_lines)
        modified_lines = original_lines.copy()
        changes_made = 0
        
        # Perform the requested operation
        if operation == "replace":
            if not pattern or replacement is None:
                return {
                    "success": False,
                    "error": "Replace operation requires both 'pattern' and 'replacement'",
                    "output": ""
                }
            
            if regex:
                flags = re.IGNORECASE if ignore_case else 0
                try:
                    compiled_pattern = re.compile(pattern, flags)
                    new_content = compiled_pattern.sub(replacement, original_content)
                    modified_lines = new_content.splitlines(keepends=True)
                    changes_made = len(compiled_pattern.findall(original_content))
                except re.error as e:
                    return {
                        "success": False,
                        "error": f"Invalid regex pattern: {e}",
                        "output": ""
                    }
            else:
                # Simple string replacement
                if ignore_case:
                    # Case-insensitive replacement
                    new_content = re.sub(re.escape(pattern), replacement, original_content, flags=re.IGNORECASE)
                else:
                    new_content = original_content.replace(pattern, replacement)
                
                modified_lines = new_content.splitlines(keepends=True)
                changes_made = original_content.count(pattern)
        
        elif operation == "insert_after":
            if not pattern or replacement is None:
                return {
                    "success": False,
                    "error": "Insert_after operation requires both 'pattern' and 'replacement'",
                    "output": ""
                }
            
            new_lines = []
            for line in modified_lines:
                new_lines.append(line)
                if (ignore_case and pattern.lower() in line.lower()) or (not ignore_case and pattern in line):
                    new_lines.append(replacement if replacement.endswith('\n') else replacement + '\n')
                    changes_made += 1
            
            modified_lines = new_lines
        
        elif operation == "insert_before":
            if not pattern or replacement is None:
                return {
                    "success": False,
                    "error": "Insert_before operation requires both 'pattern' and 'replacement'",
                    "output": ""
                }
            
            new_lines = []
            for line in modified_lines:
                if (ignore_case and pattern.lower() in line.lower()) or (not ignore_case and pattern in line):
                    new_lines.append(replacement if replacement.endswith('\n') else replacement + '\n')
                    changes_made += 1
                new_lines.append(line)
            
            modified_lines = new_lines
        
        elif operation == "append":
            if replacement is None:
                return {
                    "success": False,
                    "error": "Append operation requires 'replacement' text",
                    "output": ""
                }
            
            modified_lines.append(replacement if replacement.endswith('\n') else replacement + '\n')
            changes_made = 1
        
        elif operation == "prepend":
            if replacement is None:
                return {
                    "success": False,
                    "error": "Prepend operation requires 'replacement' text",
                    "output": ""
                }
            
            modified_lines.insert(0, replacement if replacement.endswith('\n') else replacement + '\n')
            changes_made = 1
        
        elif operation == "delete_lines":
            if not line_range:
                return {
                    "success": False,
                    "error": "Delete_lines operation requires 'line_range'",
                    "output": ""
                }
            
            try:
                start_line, end_line = parse_line_range(line_range, len(modified_lines))
                # Convert to 0-based indexing
                start_line -= 1
                end_line -= 1
                
                deleted_lines = modified_lines[start_line:end_line + 1]
                modified_lines = modified_lines[:start_line] + modified_lines[end_line + 1:]
                changes_made = len(deleted_lines)
                
            except ValueError as e:
                return {
                    "success": False,
                    "error": f"Invalid line range: {e}",
                    "output": ""
                }
        
        else:
            return {
                "success": False,
                "error": f"Unknown operation: {operation}",
                "output": ""
            }
        
        # Write modified content back to file
        new_content = ''.join(modified_lines)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        # Verify the change
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            written_content = f.read()
        
        if written_content != new_content:
            return {
                "success": False,
                "error": "Write verification failed",
                "output": ""
            }
        
        # Calculate statistics
        original_lines_count = len(original_lines)
        new_lines_count = len(modified_lines)
        original_size = len(original_content)
        new_size = len(new_content)
        
        output_parts = [
            f"✅ Successfully edited: {file_path}",
            f"🔄 Operation: {operation}",
            f"📝 Changes made: {changes_made}",
            f"📊 Lines: {original_lines_count} → {new_lines_count} (Δ{new_lines_count - original_lines_count:+d})",
            f"💾 Size: {original_size:,} → {new_size:,} bytes (Δ{new_size - original_size:+d})",
        ]
        
        if backup_path:
            output_parts.append(f"💾 Backup: {backup_path}")
        
        if changes_made == 0:
            output_parts.append("⚠️  No changes were made (pattern not found)")
        
        return {
            "success": True,
            "output": "\n".join(output_parts),
            "requires_verification": changes_made > 0,
            "metadata": {
                "file_path": str(file_path),
                "operation": operation,
                "changes_made": changes_made,
                "original_lines": original_lines_count,
                "new_lines": new_lines_count,
                "original_size": original_size,
                "new_size": new_size,
                "backup_path": str(backup_path) if backup_path else None
            }
        }
        
    except PermissionError:
        return {
            "success": False,
            "error": f"Permission denied editing file: {path}",
            "output": ""
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error editing file: {e}",
            "output": ""
        }

def parse_line_range(line_range: str, total_lines: int) -> tuple:
    """Parse line range string into start and end line numbers"""
    
    line_range = line_range.strip()
    
    if '-' in line_range:
        parts = line_range.split('-', 1)
        start_line = int(parts[0])
        end_line = int(parts[1])
    else:
        start_line = end_line = int(line_range)
    
    if start_line < 1 or end_line < 1:
        raise ValueError("Line numbers must be positive")
    
    if start_line > total_lines or end_line > total_lines:
        raise ValueError(f"Line number exceeds file length ({total_lines} lines)")
    
    if start_line > end_line:
        raise ValueError("Start line must be <= end line")
    
    return start_line, end_line