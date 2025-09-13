# Create code execution tool
code_execution_tool = '''"""
Code Execution Tool for AI Agent
===============================

Provides safe code execution capabilities for testing, validation,
and running code snippets in various programming languages.
"""

import os
import subprocess
import tempfile
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging
import time

logger = logging.getLogger(__name__)


def tool_execute_code(code: str, language: str = "python", timeout: int = 30, 
                     working_dir: Optional[str] = None) -> str:
    """
    Execute code in a specified language.
    
    Args:
        code (str): Code to execute
        language (str): Programming language (python, javascript, bash, etc.)
        timeout (int): Execution timeout in seconds
        working_dir (str): Working directory for execution
    
    Returns:
        str: Execution output and results
    """
    try:
        # Create temporary file for code
        with tempfile.NamedTemporaryFile(mode='w', suffix=f'.{_get_file_extension(language)}', 
                                       delete=False) as f:
            f.write(code)
            temp_file = f.name
        
        try:
            # Get command to execute
            command = _get_execution_command(language, temp_file)
            if not command:
                return f"Error: Language '{language}' is not supported"
            
            # Set working directory
            cwd = working_dir if working_dir and os.path.exists(working_dir) else None
            
            # Execute code
            start_time = time.time()
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=cwd
            )
            execution_time = time.time() - start_time
            
            # Format output
            output = f"Code execution results ({language}):\\n"
            output += f"Execution time: {execution_time:.2f} seconds\\n"
            output += f"Exit code: {result.returncode}\\n\\n"
            
            if result.stdout:
                output += f"📤 Output:\\n{result.stdout}\\n"
            
            if result.stderr:
                output += f"❌ Errors:\\n{result.stderr}\\n"
            
            if result.returncode == 0:
                output += "✅ Execution completed successfully"
            else:
                output += "⚠️ Execution completed with errors"
            
            logger.info(f"Code execution completed: {language}, exit code: {result.returncode}")
            return output
        
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file)
            except:
                pass
    
    except subprocess.TimeoutExpired:
        return f"Error: Code execution timed out after {timeout} seconds"
    except Exception as e:
        return f"Error executing code: {str(e)}"


def tool_validate_syntax(code: str, language: str = "python") -> str:
    """
    Validate syntax of code without executing it.
    
    Args:
        code (str): Code to validate
        language (str): Programming language
    
    Returns:
        str: Syntax validation results
    """
    try:
        if language.lower() == "python":
            try:
                compile(code, '<string>', 'exec')
                return "✅ Python syntax is valid"
            except SyntaxError as e:
                return f"❌ Python syntax error: {e}"
        
        elif language.lower() in ["javascript", "js"]:
            # Basic JavaScript syntax check using Node.js
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            try:
                result = subprocess.run(
                    ['node', '--check', temp_file],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0:
                    return "✅ JavaScript syntax is valid"
                else:
                    return f"❌ JavaScript syntax error: {result.stderr}"
            
            finally:
                os.unlink(temp_file)
        
        else:
            return f"Syntax validation not supported for language: {language}"
    
    except Exception as e:
        return f"Error validating syntax: {str(e)}"


def tool_run_tests(test_file: str, test_framework: str = "auto") -> str:
    """
    Run tests using various testing frameworks.
    
    Args:
        test_file (str): Path to test file
        test_framework (str): Testing framework (pytest, unittest, jest, etc.)
    
    Returns:
        str: Test execution results
    """
    try:
        if not os.path.exists(test_file):
            return f"Error: Test file '{test_file}' does not exist"
        
        # Auto-detect framework if not specified
        if test_framework == "auto":
            test_framework = _detect_test_framework(test_file)
        
        command = _get_test_command(test_framework, test_file)
        if not command:
            return f"Error: Test framework '{test_framework}' is not supported"
        
        # Run tests
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Format output
        output = f"Test execution results ({test_framework}):\\n"
        output += f"Exit code: {result.returncode}\\n\\n"
        
        if result.stdout:
            output += f"📊 Test Output:\\n{result.stdout}\\n"
        
        if result.stderr:
            output += f"❌ Test Errors:\\n{result.stderr}\\n"
        
        if result.returncode == 0:
            output += "✅ All tests passed"
        else:
            output += "⚠️ Some tests failed"
        
        logger.info(f"Tests executed: {test_file}, framework: {test_framework}")
        return output
    
    except subprocess.TimeoutExpired:
        return "Error: Test execution timed out"
    except Exception as e:
        return f"Error running tests: {str(e)}"


def tool_install_package(package_name: str, language: str = "python") -> str:
    """
    Install a package for the specified language.
    
    Args:
        package_name (str): Name of package to install
        language (str): Programming language
    
    Returns:
        str: Installation results
    """
    try:
        if language.lower() == "python":
            command = [sys.executable, "-m", "pip", "install", package_name]
        elif language.lower() in ["javascript", "js", "node"]:
            command = ["npm", "install", package_name]
        else:
            return f"Error: Package installation not supported for language: {language}"
        
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        output = f"Package installation results ({language}):\\n"
        output += f"Package: {package_name}\\n"
        output += f"Exit code: {result.returncode}\\n\\n"
        
        if result.stdout:
            output += f"📦 Installation Output:\\n{result.stdout}\\n"
        
        if result.stderr:
            output += f"⚠️ Installation Messages:\\n{result.stderr}\\n"
        
        if result.returncode == 0:
            output += "✅ Package installed successfully"
        else:
            output += "❌ Package installation failed"
        
        logger.info(f"Package installation: {package_name} for {language}")
        return output
    
    except Exception as e:
        return f"Error installing package: {str(e)}"


def _get_file_extension(language: str) -> str:
    """Get file extension for a programming language."""
    extensions = {
        'python': 'py',
        'javascript': 'js',
        'js': 'js',
        'bash': 'sh',
        'shell': 'sh',
        'java': 'java',
        'cpp': 'cpp',
        'c++': 'cpp',
        'c': 'c',
        'go': 'go',
        'rust': 'rs',
        'typescript': 'ts'
    }
    return extensions.get(language.lower(), 'txt')


def _get_execution_command(language: str, file_path: str) -> Optional[List[str]]:
    """Get command to execute code in specified language."""
    commands = {
        'python': [sys.executable, file_path],
        'javascript': ['node', file_path],
        'js': ['node', file_path],
        'bash': ['bash', file_path],
        'shell': ['bash', file_path],
        'go': ['go', 'run', file_path],
    }
    return commands.get(language.lower())


def _detect_test_framework(test_file: str) -> str:
    """Auto-detect testing framework based on file content."""
    try:
        with open(test_file, 'r') as f:
            content = f.read()
        
        if 'pytest' in content or 'import pytest' in content:
            return 'pytest'
        elif 'unittest' in content or 'import unittest' in content:
            return 'unittest'
        elif 'describe(' in content or 'it(' in content:
            return 'jest'
        else:
            # Default based on file extension
            if test_file.endswith('.py'):
                return 'pytest'
            elif test_file.endswith('.js'):
                return 'jest'
    except:
        pass
    
    return 'pytest'  # Default


def _get_test_command(framework: str, test_file: str) -> Optional[List[str]]:
    """Get command to run tests with specified framework."""
    commands = {
        'pytest': ['pytest', test_file, '-v'],
        'unittest': [sys.executable, '-m', 'unittest', test_file],
        'jest': ['jest', test_file],
    }
    return commands.get(framework.lower())
'''

# Save the code execution tool
with open("tools/code_execution.py", "w") as f:
    f.write(code_execution_tool)

print("Code execution tool created successfully!")