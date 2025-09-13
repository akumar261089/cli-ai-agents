# Create search and grep tools
search_tools = '''"""
Search and Content Discovery Tools for AI Agent
==============================================

Provides powerful search capabilities for finding files and content
within files using various patterns and filters.
"""

import os
import re
import fnmatch
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def tool_search_files(directory: str = ".", pattern: str = "*", recursive: bool = True, 
                     max_results: int = 100) -> str:
    """
    Search for files matching a pattern.
    
    Args:
        directory (str): Directory to search in
        pattern (str): File pattern to match (supports wildcards)
        recursive (bool): Search recursively in subdirectories
        max_results (int): Maximum number of results to return
    
    Returns:
        str: List of matching files
    """
    try:
        path = Path(directory)
        if not path.exists():
            return f"Error: Directory '{directory}' does not exist"
        
        if not path.is_dir():
            return f"Error: '{directory}' is not a directory"
        
        matches = []
        
        if recursive:
            # Use recursive glob
            for file_path in path.rglob(pattern):
                if file_path.is_file():
                    matches.append(str(file_path))
                    if len(matches) >= max_results:
                        break
        else:
            # Use non-recursive glob
            for file_path in path.glob(pattern):
                if file_path.is_file():
                    matches.append(str(file_path))
                    if len(matches) >= max_results:
                        break
        
        if not matches:
            return f"No files found matching pattern '{pattern}' in '{directory}'"
        
        result = f"Found {len(matches)} files matching '{pattern}':\\n"
        result += "\\n".join(f"📄 {match}" for match in matches)
        
        if len(matches) >= max_results:
            result += f"\\n\\n⚠️ Results limited to {max_results} files"
        
        logger.info(f"Found {len(matches)} files matching pattern: {pattern}")
        return result
    
    except Exception as e:
        return f"Error searching for files: {str(e)}"


def tool_grep_content(search_term: str, directory: str = ".", file_pattern: str = "*", 
                     recursive: bool = True, ignore_case: bool = False, 
                     max_results: int = 50, context_lines: int = 0) -> str:
    """
    Search for content within files (similar to grep command).
    
    Args:
        search_term (str): Text or regex pattern to search for
        directory (str): Directory to search in
        file_pattern (str): Pattern for files to search in
        recursive (bool): Search recursively in subdirectories
        ignore_case (bool): Ignore case when searching
        max_results (int): Maximum number of matches to return
        context_lines (int): Number of context lines to show around matches
    
    Returns:
        str: Search results with file locations and matching lines
    """
    try:
        path = Path(directory)
        if not path.exists():
            return f"Error: Directory '{directory}' does not exist"
        
        if not path.is_dir():
            return f"Error: '{directory}' is not a directory"
        
        # Compile regex pattern
        flags = re.IGNORECASE if ignore_case else 0
        try:
            pattern = re.compile(search_term, flags)
        except re.error:
            return f"Error: Invalid regex pattern '{search_term}'"
        
        matches = []
        files_searched = 0
        
        # Get list of files to search
        if recursive:
            file_paths = path.rglob(file_pattern)
        else:
            file_paths = path.glob(file_pattern)
        
        for file_path in file_paths:
            if not file_path.is_file():
                continue
            
            files_searched += 1
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                for line_num, line in enumerate(lines, 1):
                    if pattern.search(line):
                        match_info = {
                            'file': str(file_path),
                            'line_num': line_num,
                            'line': line.strip(),
                            'context_before': [],
                            'context_after': []
                        }
                        
                        # Add context lines if requested
                        if context_lines > 0:
                            start_line = max(0, line_num - context_lines - 1)
                            end_line = min(len(lines), line_num + context_lines)
                            
                            match_info['context_before'] = [
                                lines[i].strip() for i in range(start_line, line_num - 1)
                            ]
                            match_info['context_after'] = [
                                lines[i].strip() for i in range(line_num, end_line)
                            ]
                        
                        matches.append(match_info)
                        
                        if len(matches) >= max_results:
                            break
            
            except (UnicodeDecodeError, PermissionError):
                # Skip files that can't be read
                continue
            
            if len(matches) >= max_results:
                break
        
        if not matches:
            return f"No matches found for '{search_term}' in {files_searched} files"
        
        # Format results
        result = f"Found {len(matches)} matches for '{search_term}' in {files_searched} files:\\n\\n"
        
        for match in matches:
            result += f"📁 {match['file']}:{match['line_num']}\\n"
            
            # Add context before
            for ctx_line in match['context_before']:
                result += f"  {ctx_line}\\n"
            
            # Add the matching line (highlighted)
            result += f"➤ {match['line']}\\n"
            
            # Add context after
            for ctx_line in match['context_after']:
                result += f"  {ctx_line}\\n"
            
            result += "\\n"
        
        if len(matches) >= max_results:
            result += f"⚠️ Results limited to {max_results} matches"
        
        logger.info(f"Found {len(matches)} content matches for: {search_term}")
        return result
    
    except Exception as e:
        return f"Error searching content: {str(e)}"


def tool_find_and_replace(directory: str, file_pattern: str, search_term: str, 
                         replace_term: str, recursive: bool = True, 
                         dry_run: bool = True) -> str:
    """
    Find and replace text in files.
    
    Args:
        directory (str): Directory to search in
        file_pattern (str): Pattern for files to modify
        search_term (str): Text to search for
        replace_term (str): Text to replace with
        recursive (bool): Search recursively in subdirectories
        dry_run (bool): Show what would be changed without making changes
    
    Returns:
        str: Results of find and replace operation
    """
    try:
        path = Path(directory)
        if not path.exists():
            return f"Error: Directory '{directory}' does not exist"
        
        if not path.is_dir():
            return f"Error: '{directory}' is not a directory"
        
        # Get list of files to process
        if recursive:
            file_paths = path.rglob(file_pattern)
        else:
            file_paths = path.glob(file_pattern)
        
        changes = []
        files_processed = 0
        
        for file_path in file_paths:
            if not file_path.is_file():
                continue
            
            files_processed += 1
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if search_term in content:
                    new_content = content.replace(search_term, replace_term)
                    
                    # Count occurrences
                    count = content.count(search_term)
                    
                    changes.append({
                        'file': str(file_path),
                        'count': count,
                        'old_content': content,
                        'new_content': new_content
                    })
                    
                    # Perform replacement if not dry run
                    if not dry_run:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(new_content)
            
            except (UnicodeDecodeError, PermissionError) as e:
                continue
        
        if not changes:
            return f"No occurrences of '{search_term}' found in {files_processed} files"
        
        # Format results
        mode = "DRY RUN - " if dry_run else ""
        result = f"{mode}Find and replace results:\\n"
        result += f"Search term: '{search_term}'\\n"
        result += f"Replace term: '{replace_term}'\\n\\n"
        
        total_replacements = 0
        for change in changes:
            result += f"📄 {change['file']}: {change['count']} replacements\\n"
            total_replacements += change['count']
        
        result += f"\\nTotal: {total_replacements} replacements in {len(changes)} files"
        
        if dry_run:
            result += "\\n\\n⚠️ This was a dry run. No files were modified."
            result += "\\nSet dry_run=False to perform actual replacements."
        
        logger.info(f"Find and replace: {total_replacements} replacements in {len(changes)} files")
        return result
    
    except Exception as e:
        return f"Error in find and replace: {str(e)}"
'''

# Save the search tools
with open("tools/search_tools.py", "w") as f:
    f.write(search_tools)

print("Search and grep tools created successfully!")