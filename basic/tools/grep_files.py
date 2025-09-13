"""
File Search Tool (Grep)
Search for patterns within files using regular expressions.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple
import chardet

tool = {
    "name": "grep_files",
    "description": "Search for patterns in files using regular expressions",
    "parameters": {
        "pattern": {
            "type": "string",
            "description": "Pattern to search for (supports regex)",
            "required": True
        },
        "path": {
            "type": "string",
            "description": "File or directory path to search in",
            "required": False,
            "default": "."
        },
        "file_pattern": {
            "type": "string",
            "description": "File pattern to match (e.g., '*.py', '*.js')",
            "required": False,
            "default": "*"
        },
        "recursive": {
            "type": "boolean",
            "description": "Search recursively in subdirectories",
            "required": False,
            "default": True
        },
        "ignore_case": {
            "type": "boolean",
            "description": "Case-insensitive search",
            "required": False,
            "default": False
        },
        "line_numbers": {
            "type": "boolean",
            "description": "Show line numbers in results",
            "required": False,
            "default": True
        },
        "context_lines": {
            "type": "integer",
            "description": "Number of context lines to show around matches",
            "required": False,
            "default": 2
        },
        "max_matches": {
            "type": "integer",
            "description": "Maximum number of matches to return",
            "required": False,
            "default": 100
        }
    }
}

def execute(pattern: str, path: str = ".", file_pattern: str = "*", recursive: bool = True,
           ignore_case: bool = False, line_numbers: bool = True, context_lines: int = 2,
           max_matches: int = 100) -> Dict[str, Any]:
    """
    Search for patterns in files.
    
    Args:
        pattern: Search pattern (regex supported)
        path: Path to search in
        file_pattern: File pattern to match
        recursive: Search recursively
        ignore_case: Case-insensitive search
        line_numbers: Show line numbers
        context_lines: Context lines around matches
        max_matches: Maximum matches to return
    
    Returns:
        Dict with search results
    """
    
    try:
        search_path = Path(path).resolve()
        
        if not search_path.exists():
            return {
                "success": False,
                "error": f"Search path not found: {path}",
                "output": ""
            }
        
        # Compile regex pattern
        regex_flags = re.IGNORECASE if ignore_case else 0
        try:
            compiled_pattern = re.compile(pattern, regex_flags)
        except re.error as e:
            return {
                "success": False,
                "error": f"Invalid regex pattern: {e}",
                "output": ""
            }
        
        # Find files to search
        files_to_search = []
        
        if search_path.is_file():
            files_to_search = [search_path]
        else:
            # Search directory
            if recursive:
                pattern_path = f"**/{file_pattern}"
            else:
                pattern_path = file_pattern
            
            files_to_search = list(search_path.glob(pattern_path))
            files_to_search = [f for f in files_to_search if f.is_file()]
        
        # Search files
        total_matches = 0
        results = []
        files_searched = 0
        files_with_matches = 0
        
        for file_path in files_to_search:
            if total_matches >= max_matches:
                break
            
            try:
                file_matches = search_file(
                    file_path, compiled_pattern, line_numbers, 
                    context_lines, max_matches - total_matches
                )
                
                files_searched += 1
                
                if file_matches:
                    files_with_matches += 1
                    results.extend(file_matches)
                    total_matches += len(file_matches)
                
            except Exception as e:
                # Skip files that can't be read
                continue
        
        # Format output
        output_lines = [
            f"🔍 Search Pattern: {pattern}",
            f"📁 Search Path: {search_path}",
            f"📄 File Pattern: {file_pattern}",
            f"📊 Files Searched: {files_searched}",
            f"✅ Files with Matches: {files_with_matches}",
            f"🎯 Total Matches: {total_matches}",
            "=" * 80
        ]
        
        if not results:
            output_lines.append("No matches found.")
        else:
            current_file = None
            for result in results:
                if result['file'] != current_file:
                    current_file = result['file']
                    output_lines.extend([
                        "",
                        f"📄 File: {current_file}",
                        "-" * 60
                    ])
                
                # Format match
                if line_numbers:
                    line_info = f"Line {result['line_num']:4d}: "
                else:
                    line_info = ""
                
                # Highlight match in line
                highlighted_line = highlight_pattern(result['line'], compiled_pattern)
                output_lines.append(f"{line_info}{highlighted_line}")
                
                # Add context lines
                for ctx_line in result['context']:
                    output_lines.append(f"     {ctx_line}")
        
        # Add summary if truncated
        if total_matches >= max_matches:
            output_lines.extend([
                "",
                f"⚠️  Results truncated at {max_matches} matches. Use higher max_matches to see more."
            ])
        
        return {
            "success": True,
            "output": "\n".join(output_lines),
            "metadata": {
                "pattern": pattern,
                "files_searched": files_searched,
                "files_with_matches": files_with_matches,
                "total_matches": total_matches,
                "truncated": total_matches >= max_matches
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Search error: {e}",
            "output": ""
        }

def search_file(file_path: Path, pattern: re.Pattern, show_line_nums: bool, 
               context_lines: int, max_matches: int) -> List[Dict[str, Any]]:
    """Search for pattern in a single file"""
    
    matches = []
    
    try:
        # Detect encoding
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # Sample for encoding detection
            detected = chardet.detect(raw_data)
            encoding = detected['encoding'] or 'utf-8'
        
        # Read file content
        with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
            lines = f.readlines()
        
        # Search each line
        for i, line in enumerate(lines):
            if len(matches) >= max_matches:
                break
                
            if pattern.search(line):
                # Get context lines
                context = []
                start_ctx = max(0, i - context_lines)
                end_ctx = min(len(lines), i + context_lines + 1)
                
                for ctx_i in range(start_ctx, end_ctx):
                    if ctx_i != i:  # Skip the match line itself
                        ctx_line = lines[ctx_i].rstrip()
                        context.append(f"{'>' if ctx_i < i else '<'} {ctx_line}")
                
                matches.append({
                    'file': str(file_path),
                    'line_num': i + 1,
                    'line': line.rstrip(),
                    'context': context
                })
    
    except (UnicodeDecodeError, PermissionError, OSError):
        # Skip files that can't be read
        pass
    
    return matches

def highlight_pattern(text: str, pattern: re.Pattern) -> str:
    """Highlight pattern matches in text"""
    
    def replace_match(match):
        return f">>>{match.group()}<<<"
    
    return pattern.sub(replace_match, text)