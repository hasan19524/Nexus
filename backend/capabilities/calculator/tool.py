import ast
import operator
import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Evaluate a mathematical expression. Supports basic arithmetic (+, -, *, /, %, **) and parentheses."
    parameters = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The mathematical expression to evaluate, e.g., '2 + 3 * 4'",
            }
        },
        "required": ["expression"],
    }

    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.Mod: operator.mod,
    }

    def _safe_eval(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            return self._operators[type(node.op)](
                self._safe_eval(node.left), self._safe_eval(node.right)
            )
        elif isinstance(node, ast.UnaryOp):
            return self._operators[type(node.op)](self._safe_eval(node.operand))
        else:
            raise TypeError(f"Unsupported syntax: {type(node)}")

    async def execute(self, context: ExecutionContext, expression: str) -> ToolResult:
        start_time = time.time()
        try:
            tree = ast.parse(expression, mode="eval").body
            result = self._safe_eval(tree)
            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data={"result": result},
                execution_time=time.time() - start_time,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="local",
                error=f"Invalid mathematical expression: {str(e)}",
                execution_time=time.time() - start_time,
            )
