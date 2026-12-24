# tool_orchestrator.py — Detects tool calls in LLM output and executes them

import json
import re
import asyncio
import tools.crm_tools          as crm_tool
import tools.calculator_tool   as calculator_tool
import tools.order_lookup_tool as order_lookup_tool
import tools.delivery_zone_tool as delivery_zone_tool
# ── Tool registry ─────────────────────────────────────────

TOOLS = {
    "crm":           crm_tool,
    "calculator":    calculator_tool,
    "order_lookup":  order_lookup_tool,
    "delivery_zone": delivery_zone_tool,
}

TOOL_DEFS = {name: mod.TOOL_DEF for name, mod in TOOLS.items()}

def extract_tool_call(text: str) -> dict | None:
    # Try <tool_call> tags first
    match = TOOL_CALL_PATTERN.search(text)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass
    
    # Fallback: detect raw JSON with "tool" key
    raw_match = re.search(r'\{[^{}]*"tool"\s*:\s*"[^"]+?"[^{}]*\}', text, re.DOTALL)
    if raw_match:
        try:
            return json.loads(raw_match.group(0).strip())
        except json.JSONDecodeError:
            pass
    
    return None

def strip_tool_call(text: str) -> str:
    # Strip <tool_call> tags
    text = TOOL_CALL_PATTERN.sub("", text).strip()
    # Strip raw JSON tool calls
    text = re.sub(r'\{[^{}]*"tool"\s*:\s*"[^"]+?"[^{}]*\}', "", text, flags=re.DOTALL).strip()
    return text

def get_tool_descriptions() -> str:
    """
    Returns a string describing all tools for injection into the system prompt.
    """
    lines = ["[AVAILABLE TOOLS]",
             "You can call a tool by outputting ONLY this JSON block on its own line:",
             '<tool_call>{"tool": "tool_name", "args": {...}}</tool_call>',
             "After the tool runs, you will receive the result and should use it to answer.",
             ""]
    for name, td in TOOL_DEFS.items():
        lines.append(f"Tool: {name}")
        lines.append(f"  Description: {td['description']}")
        lines.append(f"  Args: {json.dumps(td['schema'], indent=4)}")
        lines.append("")
    return "\n".join(lines)

# ── Tool call detection ───────────────────────────────────

TOOL_CALL_PATTERN = re.compile(
    r'<tool_call>(.*?)</tool_call>', re.DOTALL
)

def extract_tool_call(text: str) -> dict | None:
    """
    Look for <tool_call>{...}</tool_call> in LLM output.
    Returns parsed dict or None.
    """
    match = TOOL_CALL_PATTERN.search(text)
    if not match:
        return None
    try:
        return json.loads(match.group(1).strip())
    except json.JSONDecodeError:
        return None

def strip_tool_call(text: str) -> str:
    # Strip <tool_call>...</tool_call> blocks
    text = TOOL_CALL_PATTERN.sub("", text).strip()
    # Strip raw JSON tool calls
    text = re.sub(r'\{[^{}]*"tool"\s*:\s*"[^"]+?"[^{}]*\}', "", text, flags=re.DOTALL).strip()
    # Strip any leftover empty lines at start
    text = re.sub(r'^\s*\n+', '', text).strip()
    return text
# ── Tool execution ────────────────────────────────────────

async def execute_tool(tool_name: str, args: dict) -> str:
    """
    Execute a tool by name with given args.
    Returns result string or error message.
    """
    module = TOOLS.get(tool_name)
    if not module:
        return f"Unknown tool: '{tool_name}'. Available: {list(TOOLS.keys())}"
    try:
        result = await asyncio.wait_for(module.run(args), timeout=8)
        return result
    except asyncio.TimeoutError:
        return f"Tool '{tool_name}' timed out after 8 seconds."
    except Exception as e:
        return f"Tool '{tool_name}' failed: {str(e)}"

async def handle_tool_call(llm_output: str) -> tuple[str | None, str | None]:
    """
    Check if LLM output contains a tool call.
    If yes: execute and return (tool_name, result_string).
    If no: return (None, None).
    """
    parsed = extract_tool_call(llm_output)
    if not parsed:
        return None, None

    tool_name = parsed.get("tool", "")
    args      = parsed.get("args", {})

    print(f"[TOOL] Calling '{tool_name}' with args: {args}")
    result = await execute_tool(tool_name, args)
    print(f"[TOOL] Result: {result[:200]}")
    return tool_name, result