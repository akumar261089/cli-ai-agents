# Create the main.py file with the core agent architecture
main_py_content = '''#!/usr/bin/env python3
"""
AI CLI Agent - Software Engineer Companion
===========================================

A comprehensive AI agent designed to assist with software development tasks.
Features intelligent tool calling, multi-iteration problem solving, and 
verification capabilities.

Usage:
    python main.py "Your request here"
    python main.py --interactive  # Start interactive mode
    python main.py --help        # Show help
"""

import os
import sys
import json
import argparse
import logging
from typing import Dict, List, Any, Optional, Tuple
import importlib.util
from pathlib import Path
import re

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for managing and loading available tools."""
    
    def __init__(self, tools_directory: str = "tools"):
        self.tools_directory = Path(tools_directory)
        self.tools: Dict[str, Any] = {}
        self.load_tools()
    
    def load_tools(self):
        """Dynamically load all tools from the tools directory."""
        logger.info(f"Loading tools from {self.tools_directory}")
        
        if not self.tools_directory.exists():
            logger.warning(f"Tools directory {self.tools_directory} does not exist")
            return
        
        for tool_file in self.tools_directory.glob("*.py"):
            if tool_file.name.startswith("__"):
                continue
                
            try:
                # Load the module dynamically
                spec = importlib.util.spec_from_file_location(
                    tool_file.stem, tool_file
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Look for tool functions (those with 'tool_' prefix)
                for attr_name in dir(module):
                    if attr_name.startswith("tool_"):
                        tool_func = getattr(module, attr_name)
                        if callable(tool_func):
                            # Remove 'tool_' prefix for the registry
                            tool_name = attr_name[5:]  
                            self.tools[tool_name] = tool_func
                            logger.info(f"Loaded tool: {tool_name}")
                            
            except Exception as e:
                logger.error(f"Failed to load tool from {tool_file}: {e}")
    
    def get_tool(self, name: str) -> Optional[callable]:
        """Get a tool function by name."""
        return self.tools.get(name)
    
    def list_tools(self) -> List[str]:
        """Get list of available tool names."""
        return list(self.tools.keys())
    
    def get_tool_descriptions(self) -> Dict[str, str]:
        """Get descriptions of all available tools."""
        descriptions = {}
        for name, func in self.tools.items():
            descriptions[name] = func.__doc__ or "No description available"
        return descriptions


class ResponseParser:
    """Parse and validate LLM responses for tool calls."""
    
    @staticmethod
    def is_tool_call(response: str) -> bool:
        """Check if the response contains a tool call."""
        try:
            data = json.loads(response.strip())
            return isinstance(data, dict) and data.get("tool_call") is True
        except (json.JSONDecodeError, AttributeError):
            # Try to find JSON-like structure in the response
            json_pattern = r'\\{[^{}]*"tool_call"\\s*:\\s*true[^{}]*\\}'
            return bool(re.search(json_pattern, response, re.IGNORECASE | re.DOTALL))
    
    @staticmethod
    def extract_tool_call(response: str) -> Optional[Dict[str, Any]]:
        """Extract tool call information from response."""
        try:
            # First try direct JSON parsing
            data = json.loads(response.strip())
            if isinstance(data, dict) and data.get("tool_call"):
                return data
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from within the response
        json_pattern = r'\\{[^{}]*"tool_call"[^{}]*\\}'
        match = re.search(json_pattern, response, re.IGNORECASE | re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        
        return None
    
    @staticmethod
    def validate_tool_call(tool_call: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate the structure of a tool call."""
        required_fields = ["tool_call", "tool_name"]
        
        for field in required_fields:
            if field not in tool_call:
                return False, f"Missing required field: {field}"
        
        if not isinstance(tool_call["tool_call"], bool) or not tool_call["tool_call"]:
            return False, "tool_call must be true"
        
        if not isinstance(tool_call["tool_name"], str):
            return False, "tool_name must be a string"
        
        if "parameters" in tool_call and not isinstance(tool_call["parameters"], dict):
            return False, "parameters must be a dictionary"
        
        return True, "Valid tool call"


class LLMInterface:
    """Interface for interacting with various LLM providers."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.current_provider = None
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the LLM client based on configuration."""
        for provider_config in self.config.get("model_preferences", []):
            try:
                provider = provider_config["provider"]
                api_key_env = provider_config["api_key_env"]
                
                if not os.getenv(api_key_env):
                    logger.warning(f"API key not found for {provider}: {api_key_env}")
                    continue
                
                if provider == "google":
                    import google.generativeai as genai
                    genai.configure(api_key=os.getenv(api_key_env))
                    self.client = genai.GenerativeModel(provider_config["model"])
                    self.current_provider = provider
                    logger.info(f"Initialized {provider} client")
                    break
                    
                elif provider == "openai":
                    import openai
                    self.client = openai.OpenAI(api_key=os.getenv(api_key_env))
                    self.current_provider = provider
                    logger.info(f"Initialized {provider} client")
                    break
                    
                elif provider == "anthropic":
                    import anthropic
                    self.client = anthropic.Anthropic(api_key=os.getenv(api_key_env))
                    self.current_provider = provider
                    logger.info(f"Initialized {provider} client")
                    break
                    
            except ImportError as e:
                logger.warning(f"Provider {provider} not available: {e}")
            except Exception as e:
                logger.error(f"Failed to initialize {provider}: {e}")
        
        if not self.client:
            raise Exception("No LLM provider could be initialized")
    
    def generate_response(self, prompt: str, system_prompt: str) -> str:
        """Generate a response from the LLM."""
        try:
            if self.current_provider == "google":
                response = self.client.generate_content(
                    f"System: {system_prompt}\\n\\nUser: {prompt}"
                )
                return response.text
                
            elif self.current_provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.config["model_preferences"][0]["model"],
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=self.config.get("temperature", 0.1),
                    max_tokens=self.config.get("max_tokens", 4000)
                )
                return response.choices[0].message.content
                
            elif self.current_provider == "anthropic":
                response = self.client.messages.create(
                    model=self.config["model_preferences"][0]["model"],
                    system=system_prompt,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.config.get("temperature", 0.1),
                    max_tokens=self.config.get("max_tokens", 4000)
                )
                return response.content[0].text
                
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise


class AIAgent:
    """Main AI Agent class that orchestrates tool calling and response generation."""
    
    def __init__(self, config_path: str = "prompts/systemprompt.json"):
        self.config = self._load_config(config_path)
        self.tool_registry = ToolRegistry()
        self.llm = LLMInterface(self.config)
        self.parser = ResponseParser()
        self.conversation_history = []
        self.max_iterations = self.config.get("tool_calling", {}).get("max_iterations", 10)
        self.verification_enabled = self.config.get("tool_calling", {}).get("verification_enabled", True)
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load config from {config_path}: {e}")
            raise
    
    def process_request(self, user_input: str) -> str:
        """Process a user request through multiple iterations if needed."""
        logger.info(f"Processing request: {user_input[:100]}...")
        
        self.conversation_history.append({"role": "user", "content": user_input})
        
        iteration = 0
        current_prompt = user_input
        
        while iteration < self.max_iterations:
            iteration += 1
            logger.info(f"Iteration {iteration}")
            
            # Generate LLM response
            system_prompt = self.config["system_prompt"]
            response = self.llm.generate_response(current_prompt, system_prompt)
            
            logger.info(f"LLM Response length: {len(response)}")
            
            # Check if response contains a tool call
            if self.parser.is_tool_call(response):
                tool_call = self.parser.extract_tool_call(response)
                
                if not tool_call:
                    logger.error("Failed to extract tool call from response")
                    break
                
                # Validate tool call structure
                is_valid, validation_message = self.parser.validate_tool_call(tool_call)
                if not is_valid:
                    logger.error(f"Invalid tool call: {validation_message}")
                    break
                
                # Execute tool call
                tool_result = self._execute_tool_call(tool_call)
                
                # Add tool execution to conversation history
                self.conversation_history.append({
                    "role": "assistant", 
                    "content": response,
                    "tool_call": tool_call
                })
                self.conversation_history.append({
                    "role": "tool",
                    "content": tool_result
                })
                
                # Prepare next prompt with tool result
                current_prompt = f"Tool execution result: {tool_result}\\n\\nPlease continue or provide final response."
                
            else:
                # No tool call detected, this is the final response
                self.conversation_history.append({"role": "assistant", "content": response})
                logger.info(f"Final response generated after {iteration} iterations")
                return response
        
        logger.warning(f"Max iterations ({self.max_iterations}) reached")
        return "I've reached the maximum number of iterations. Please try breaking down your request into smaller parts."
    
    def _execute_tool_call(self, tool_call: Dict[str, Any]) -> str:
        """Execute a tool call and return the result."""
        tool_name = tool_call["tool_name"]
        parameters = tool_call.get("parameters", {})
        reasoning = tool_call.get("reasoning", "No reasoning provided")
        
        logger.info(f"Executing tool: {tool_name}")
        logger.info(f"Reasoning: {reasoning}")
        logger.info(f"Parameters: {parameters}")
        
        # Get the tool function
        tool_func = self.tool_registry.get_tool(tool_name)
        if not tool_func:
            error_msg = f"Tool '{tool_name}' not found. Available tools: {self.tool_registry.list_tools()}"
            logger.error(error_msg)
            return error_msg
        
        try:
            # Execute the tool
            if parameters:
                result = tool_func(**parameters)
            else:
                result = tool_func()
            
            logger.info(f"Tool execution successful")
            
            # Verification step if enabled
            if self.verification_enabled:
                verification_result = self._verify_tool_result(tool_name, parameters, result)
                if verification_result:
                    result += f"\\n\\nVerification: {verification_result}"
            
            return str(result)
            
        except Exception as e:
            error_msg = f"Error executing tool '{tool_name}': {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _verify_tool_result(self, tool_name: str, parameters: Dict[str, Any], result: str) -> str:
        """Verify the result of a tool execution."""
        # Basic verification logic - can be extended
        if tool_name in ["read_file", "write_file", "edit_file"]:
            if "error" in result.lower() or "failed" in result.lower():
                return "⚠️ Tool execution may have encountered issues"
            else:
                return "✅ Tool execution completed successfully"
        
        return "✅ Tool execution completed"
    
    def get_available_tools(self) -> Dict[str, str]:
        """Get descriptions of available tools."""
        return self.tool_registry.get_tool_descriptions()
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")


def main():
    """Main entry point for the CLI agent."""
    parser = argparse.ArgumentParser(
        description="AI CLI Agent - Software Engineer Companion",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "request",
        nargs="?",
        help="The request to process"
    )
    
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Start interactive mode"
    )
    
    parser.add_argument(
        "--list-tools", "-lt",
        action="store_true",
        help="List available tools"
    )
    
    parser.add_argument(
        "--config", "-c",
        default="prompts/systemprompt.json",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--debug", "-d",
        action="store_true",
        help="Enable debug logging"
    )
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize the agent
        agent = AIAgent(args.config)
        
        if args.list_tools:
            print("\\n🔧 Available Tools:")
            print("=" * 50)
            tools = agent.get_available_tools()
            for name, desc in tools.items():
                print(f"• {name}: {desc}")
            return
        
        if args.interactive:
            print("🤖 AI CLI Agent - Interactive Mode")
            print("=" * 50)
            print("Type 'quit', 'exit', or 'q' to exit")
            print("Type 'clear' to clear conversation history")
            print("Type 'tools' to list available tools")
            print()
            
            while True:
                try:
                    user_input = input("👤 You: ").strip()
                    
                    if user_input.lower() in ['quit', 'exit', 'q']:
                        print("\\n👋 Goodbye!")
                        break
                    
                    if user_input.lower() == 'clear':
                        agent.clear_history()
                        print("🗑️ Conversation history cleared")
                        continue
                    
                    if user_input.lower() == 'tools':
                        tools = agent.get_available_tools()
                        print("\\n🔧 Available Tools:")
                        for name, desc in tools.items():
                            print(f"• {name}: {desc}")
                        continue
                    
                    if not user_input:
                        continue
                    
                    print("\\n🤖 Assistant:", end=" ")
                    response = agent.process_request(user_input)
                    print(response)
                    print()
                    
                except KeyboardInterrupt:
                    print("\\n\\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"\\n❌ Error: {e}")
        
        elif args.request:
            print("🤖 AI CLI Agent")
            print("=" * 50)
            response = agent.process_request(args.request)
            print("\\n📝 Response:")
            print(response)
        
        else:
            parser.print_help()
    
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
'''

# Write the main.py file
with open("main.py", "w") as f:
    f.write(main_py_content)

print("Main.py file created successfully!")
print(f"File size: {len(main_py_content)} characters")