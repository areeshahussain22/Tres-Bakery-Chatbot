# tools/calculator_tool.py — Safe calculator using AST (no eval)

import ast
import asyncio
import operator

TOOL_DEF = {
    "name": "calculator",
    "description": (
        "Evaluate a mathematical expression and return the result. "
        "Use this when the customer asks for a total, price calculation, or any arithmetic. "
        "Example: '3 * 4.50 + 2 * 3.00'"
    ),
    "schema": {
        "expression": "string — a mathematical expression e.g. '3 * 4.50 + 2 * 3.00'"
    }
}

# Safe operators only
OPERATORS = {
    ast.Add:  operator.add,
    ast.Sub:  operator.sub,
    ast.Mult: operator.mul,
    ast.Div:  operator.truediv,
    ast.Pow:  operator.pow,
    ast.USub: operator.neg,
}

def _safe_eval(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric constants allowed")
    elif isinstance(node, ast.BinOp):
        op = OPERATORS.get(type(node.op))
        if not op:
            raise ValueError(f"Operator not allowed: {type(node.op).__name__}")
        return op(_safe_eval(node.left), _safe_eval(node.right))
    elif isinstance(node, ast.UnaryOp):
        op = OPERATORS.get(type(node.op))
        if not op:
            raise ValueError(f"Operator not allowed")
        return op(_safe_eval(node.operand))
    else:
        raise ValueError(f"Unsupported expression type: {type(node).__name__}")

def calculate(expression: str) -> str:
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = _safe_eval(tree.body)
        # Format nicely
        if isinstance(result, float):
            return f"${result:.2f}" if result >= 0 else f"-${abs(result):.2f}"
        return str(result)
    except ZeroDivisionError:
        return "Error: division by zero"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

async def run(args: dict) -> str:
    try:
        expression = args.get("expression", "").strip()
        if not expression:
            return "Error: no expression provided"

        result = await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(None, calculate, expression),
            timeout=5
        )
        return f"Result of {expression} = {result}"

    except asyncio.TimeoutError:
        return "Calculator timed out."
    except Exception as e:
        return f"Calculator error: {str(e)}"