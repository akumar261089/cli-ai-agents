#!/usr/bin/env python3
"""
AI CLI Agent - A Software Engineering Companion
A powerful AI agent that can help with file operations, code analysis, and development tasks.
"""

import json
import os
import sys
import re
import subprocess
import argparse
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from pathlib import Path
import importlib.util
import traceback

# Attempt to import the Gemini library
try:
    import google.generativeai as genai
except ImportError:
    print("⚠️  'google-generativeai' package not found. Please install it to use the real LLM.")
    print("Run: pip install google-generativeai")
    genai = None

@dataclass
class ToolResult:
    """Result from a tool execution"""
    success: bool
    output: str
    error: Optional[str] = None
    requires_verification: bool = False

@dataclass
class AgentResponse:
    """Response from the AI agent"""
    content: str
    tool_calls: List[Dict[str, Any]]
    is_complete: bool = False
    verification_needed: bool = False

class AIAgent:
    """Main AI Agent class that orchestrates all operations"""
    
    def __init__(self, config_path: str = "prompts/systemprompt.json"):
        self.config_path = config_path
        self.system_prompt = self._load_system_prompt()
        self.tools = self._load_tools()
        self.conversation_history = []
        self.max_iterations = 10
        
        # --- FIX START: Initialize attributes and configure Gemini ---
        self.model = None
        # Use simulation if the API key is not set or the library is not installed
        self.use_simulation = not (os.getenv("GEMINI_API_KEY") and genai)
        
        if not self.use_simulation:
            try:
                genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
                self.model = genai.GenerativeModel('gemini-2.0-flash')
                print("✅ Gemini API configured successfully.")
            except Exception as e:
                print(f"❌ Error configuring Gemini API: {e}")
                print("... Falling back to simulation mode.")
                self.use_simulation = True
        # --- FIX END ---
        
    def _load_system_prompt(self) -> str:
        """Load system prompt from JSON configuration"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                return config.get('system_prompt', '')
        except FileNotFoundError:
            print(f"❌ System prompt file not found: {self.config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in system prompt file: {e}")
            sys.exit(1)
    
    def _load_tools(self) -> Dict[str, Any]:
        """Dynamically load all tools from tools/ directory"""
        tools = {}
        tools_dir = Path("tools")
        
        if not tools_dir.exists():
            print("⚠️  Tools directory not found. Creating...")
            tools_dir.mkdir(exist_ok=True)
            return tools
        
        for tool_file in tools_dir.glob("*.py"):
            if tool_file.name.startswith("__"):
                continue
                
            try:
                spec = importlib.util.spec_from_file_location(
                    tool_file.stem, tool_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Each tool should have a 'tool' dictionary with metadata
                if hasattr(module, 'tool'):
                    tool_name = module.tool['name']
                    tools[tool_name] = module
                    print(f"✅ Loaded tool: {tool_name}")
                
            except Exception as e:
                print(f"⚠️  Failed to load tool {tool_file.name}: {e}")
        
        return tools
    
    def _parse_llm_response(self, response: str) -> AgentResponse:
        """Parse LLM response to identify tool calls vs regular responses"""
        
        # Pattern to match tool calls in format: <tool:tool_name arg1="value1" arg2="value2">
        tool_call_pattern = r'<tool:(\w+)([^>]*)>'
        tool_calls = []
        
        # Find all tool calls
        matches = re.finditer(tool_call_pattern, response)
        for match in matches:
            tool_name = match.group(1)
            args_str = match.group(2).strip()
            
            # Parse arguments
            args = {}
            if args_str:
                # Simple argument parsing (supports quoted values)
                arg_pattern = r'(\w+)=["\']([^"\']*)["\']|(\w+)=(\S+)'
                for arg_match in re.finditer(arg_pattern, args_str):
                    if arg_match.group(1):
                        args[arg_match.group(1)] = arg_match.group(2)
                    else:
                        args[arg_match.group(3)] = arg_match.group(4)
            
            tool_calls.append({
                'name': tool_name,
                'args': args,
                'raw_match': match.group(0)
            })
        
        # Remove tool calls from content to get the actual response
        clean_content = response
        for tool_call in tool_calls:
            clean_content = clean_content.replace(tool_call['raw_match'], '')
        
        clean_content = clean_content.strip()
        
        # Check if response indicates completion
        completion_indicators = [
            "task completed", "finished", "done", "complete",
            "no further action needed", "task accomplished"
        ]
        is_complete = any(indicator in clean_content.lower() for indicator in completion_indicators)
        
        # Check if verification is needed
        verification_indicators = [
            "please verify", "confirm", "check if", "validate",
            "does this look correct", "is this what you wanted"
        ]
        verification_needed = any(indicator in clean_content.lower() for indicator in verification_indicators)
        
        return AgentResponse(
            content=clean_content,
            tool_calls=tool_calls,
            is_complete=is_complete,
            verification_needed=verification_needed
        )
    
    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> ToolResult:
        """Execute a specific tool with given arguments"""
        
        if tool_name not in self.tools:
            return ToolResult(
                success=False,
                output="",
                error=f"Unknown tool: {tool_name}. Available tools: {list(self.tools.keys())}"
            )
        
        try:
            tool_module = self.tools[tool_name]
            
            # Each tool should have an 'execute' function
            if not hasattr(tool_module, 'execute'):
                return ToolResult(
                    success=False,
                    output="",
                    error=f"Tool {tool_name} missing execute function"
                )
            
            result = tool_module.execute(**args)
            
            # Handle different return types
            if isinstance(result, ToolResult):
                return result
            elif isinstance(result, dict):
                return ToolResult(
                    success=result.get('success', True),
                    output=result.get('output', str(result)),
                    error=result.get('error'),
                    requires_verification=result.get('requires_verification', False)
                )
            else:
                return ToolResult(success=True, output=str(result))
        
        except Exception as e:
            return ToolResult(
                success=False,
                output="",
                error=f"Tool execution error: {str(e)}\n{traceback.format_exc()}"
            )
    
    def _simulate_llm_response(self, prompt: str) -> str:
        """
        Simulate LLM response based on the prompt and system instructions.
        In a real implementation, this would call an actual LLM API.
        """
        
        # This is a simulation - in practice, you'd call OpenAI, Claude, etc.
        # The response should follow the pattern established in the system prompt
        
        # Simple rule-based responses for common scenarios
        prompt_lower = prompt.lower()
        
        if "list files" in prompt_lower or "show files" in prompt_lower:
            return "I'll list the files in the current directory for you.\n\n<tool:list_files path=\".\">"
        
        elif "read" in prompt_lower and "file" in prompt_lower:
            # Extract filename if mentioned
            words = prompt.split()
            filename = None
            for i, word in enumerate(words):
                if word in ["read", "show", "display"] and i + 1 < len(words):
                    filename = words[i + 1]
                    break
            
            if filename:
                return f"I'll read the contents of {filename} for you.\n\n<tool:read_file path=\"{filename}\">"
            else:
                return "Please specify which file you'd like me to read."
        
        elif "write" in prompt_lower and "file" in prompt_lower:
            return "I can help you write to a file. Please provide the filename and content you'd like to write."
        
        elif "search" in prompt_lower or "grep" in prompt_lower:
            return "I can help you search through files. What pattern are you looking for and in which files?"
        
        else:
            return f"""Hello! I'm your AI software engineering companion. 

I can help you with:
- 📁 Reading and writing files
- 📋 Listing and searching directories  
- 🔍 Searching through code with patterns
- ✏️ Editing files with advanced operations
- 🛠️ Code analysis and project management

What would you like me to help you with today? You can ask me things like:
- "list all Python files in this directory"
- "read the contents of main.py"
- "search for TODO comments in all files"
- "help me analyze this codebase"

Just tell me what you need in natural language!"""

    # --- FIX START: Add the missing _call_llm method ---
    def _call_llm(self, prompt: str) -> str:
        """Call the actual Gemini LLM API"""
        if not self.model:
            return "Error: Gemini model not initialized. Check your API key and library installation."
        try:
            response = self.model.generate_content(prompt)
            # Handle cases where the response might be blocked
            if not response.parts:
                 return "Error: The response from the API was empty or blocked. This may be due to safety settings."
            return response.text
        except Exception as e:
            error_message = f"Gemini API call failed: {str(e)}"
            print(f"❌ {error_message}")
            return error_message
    # --- FIX END ---
            
    def _verify_with_user(self, message: str) -> bool:
        """Ask user for verification"""
        print(f"\n🔍 Verification needed: {message}")
        response = input("Proceed? (y/n): ").lower().strip()
        return response in ['y', 'yes', 'true', '1']
    
    def process_request(self, user_request: str) -> str:
        """Process a user request through multiple iterations if needed"""
        
        print(f"\n🤖 Processing request: {user_request}")
        
        # Add to conversation history
        self.conversation_history.append(f"User: {user_request}")
        
        # Build context for LLM
        context = f"""
System Prompt: {self.system_prompt}

Available Tools: {list(self.tools.keys())}

Conversation History:
{chr(10).join(self.conversation_history[-5:])}  # Last 5 messages

Current Request: {user_request}

Please respond with your analysis and any tool calls needed in the format <tool:tool_name arg1="value1" arg2="value2">
"""
        
        iteration = 0
        current_response = ""
        
        while iteration < self.max_iterations:
            iteration += 1
            print(f"\n📝 Iteration {iteration}")
            
            # Get LLM response
            # --- FIX: Changed from getattr to direct access ---
            if self.use_simulation:
                print("🔄 Using simulation mode (set GEMINI_API_KEY to use real LLM)")
                llm_response = self._simulate_llm_response(context)
            else:
                print("🧠 Calling Gemini LLM...")
                llm_response = self._call_llm(context)
            
            self.conversation_history.append(f"Assistant: {llm_response}")
            
            # Parse the response
            parsed_response = self._parse_llm_response(llm_response)
            
            # Display the response content
            if parsed_response.content:
                print(f"💬 Response: {parsed_response.content}")
                current_response = parsed_response.content
            
            # Execute any tool calls
            tool_outputs = []
            for tool_call in parsed_response.tool_calls:
                print(f"🔧 Executing tool: {tool_call['name']} with args: {tool_call['args']}")
                
                result = self._execute_tool(tool_call['name'], tool_call['args'])
                
                if result.requires_verification:
                    if not self._verify_with_user(f"About to execute {tool_call['name']}"):
                        print("❌ Operation cancelled by user")
                        continue
                    
                    # Re-execute after confirmation
                    result = self._execute_tool(tool_call['name'], tool_call['args'])
                
                if result.success:
                    print(f"✅ Tool output: {result.output}")
                    tool_outputs.append(result.output)
                    self.conversation_history.append(f"Tool {tool_call['name']}: {result.output}")
                else:
                    print(f"❌ Tool error: {result.error}")
                    self.conversation_history.append(f"Tool {tool_call['name']} error: {result.error}")
                    # Continue with error context for next iteration
            
            # Check if task is complete
            if parsed_response.is_complete and not parsed_response.tool_calls:
                print("✅ Task completed successfully!")
                break
            
            # Check if verification is needed
            if parsed_response.verification_needed:
                if self._verify_with_user(parsed_response.content):
                    print("✅ Verification confirmed")
                else:
                    print("❌ Verification failed - please provide feedback")
                    feedback = input("What would you like me to do differently? ")
                    context += f"\nUser feedback: {feedback}"
                    continue
            
            # If there were tool calls, continue with their output
            if tool_outputs:
                context += f"\nTool outputs from iteration {iteration}: " + "; ".join(tool_outputs)
            
            # If no tool calls and response seems incomplete, break
            if not parsed_response.tool_calls and not parsed_response.verification_needed:
                break
        
        if iteration >= self.max_iterations:
            print("⚠️  Reached maximum iterations. Task may be incomplete.")
        
        return current_response

def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(description="AI CLI Agent - Software Engineering Companion")
    parser.add_argument("request", nargs="*", help="Your request to the AI agent")
    parser.add_argument("--config", default="prompts/systemprompt.json", help="Path to system prompt config")
    parser.add_argument("--interactive", "-i", action="store_true", help="Start interactive mode")
    
    args = parser.parse_args()
    
    # Initialize agent
    try:
        agent = AIAgent(args.config)
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")
        sys.exit(1)
    
    print("🤖 AI CLI Agent initialized successfully!")
    print(f"📁 Loaded {len(agent.tools)} tools: {list(agent.tools.keys())}")
    
    if args.interactive or not args.request:
        # Interactive mode
        print("\n💬 Interactive mode started. Type 'exit' to quit.")
        
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                response = agent.process_request(user_input)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    else:
        # Single request mode
        request = " ".join(args.request)
        response = agent.process_request(request)

if __name__ == "__main__":
    main()