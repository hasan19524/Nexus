import time
from core.tools.base_provider import BaseProvider
from core.tools.registry import tool_registry
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class LocalProvider(BaseProvider):
    """Executes local Python capabilities."""

    async def execute(
        self, tool_name: str, params: dict, context: ExecutionContext
    ) -> ToolResult:
        tool = tool_registry.get_tool(tool_name)

        if not tool:
            return ToolResult(
                success=False,
                capability_name=tool_name,
                provider="local",
                error="Capability not found in registry",
                execution_time=0.0,
            )

        try:
            result = await tool.execute(context, **params)
            return result
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=tool_name,
                provider="local",
                error=f"Execution failed: {str(e)}",
                execution_time=0.0,
            )
