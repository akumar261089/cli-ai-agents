# tools/help_tool.py

from pathlib import Path
import importlib.util

tool = {
    "name": "help",
    "description": "Show usage and parameters for any tool or list all available tools",
    "parameters": {
        "name": {
            "type": "string",
            "description": "Name of the tool to show help for (optional, lists all tools if not provided)",
            "required": False,
            "default": None
        }
    }
}

def execute(name: str = None):
    """
    Show detailed help for a specific tool or list all tools if no name is provided.
    
    Args:
        name: Tool name (optional). If not provided, lists all available tools.
        
    Returns:
        Dict with success status and output string
    """
    tools_dir = Path("tools")
    if not tools_dir.exists():
        return {"success": False, "output": "", "error": "Tools directory not found"}

    # Discover all tools
    tool_files = [f for f in tools_dir.glob("*.py") if not f.name.startswith("__")]
    available_tools = {}
    for f in tool_files:
        try:
            spec = importlib.util.spec_from_file_location(f.stem, f)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "tool"):
                available_tools[module.tool["name"]] = module.tool
        except Exception:
            continue  # Skip broken tools

    if not available_tools:
        return {"success": False, "output": "", "error": "No valid tools found in tools directory"}

    # List all tools if no name given
    if not name:
        tool_list = "\n".join([f"- {t}: {available_tools[t]['description']}" for t in sorted(available_tools)])
        output = f"Available tools:\n{tool_list}"
        return {"success": True, "output": output}

    # Check if tool exists
    if name not in available_tools:
        return {
            "success": False,
            "output": "",
            "error": f"Tool '{name}' not found. Available tools: {', '.join(sorted(available_tools))}"
        }

    # Format tool parameters
    t = available_tools[name]
    params = t.get("parameters", {})
    param_lines = []
    for k, v in params.items():
        required = "[required]" if v.get("required") else f"[optional, default={v.get('default')}]"
        param_lines.append(f"- {k} ({v['type']}): {v['description']} {required}")

    output = f"Tool: {t['name']}\nDescription: {t['description']}\nParameters:\n" + "\n".join(param_lines)

    return {"success": True, "output": output}
