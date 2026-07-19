import time
from core.tools.registry import tool_registry
from core.tools.permissions import permission_manager
from core.tools.providers.local_provider import LocalProvider
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult

class ToolManager:
    """The Kernel orchestrator. Closed for modification."""
    
    def __init__(self):
        self.local_provider = LocalProvider()
        # Future: self.mcp_provider = MCPProvider()

    async def execute(self, tool_name: str, params: dict, context: ExecutionContext) -> ToolResult:
        start_time = time.time()
        
        # 1. Check if tool exists
        if not tool_registry.get_tool(tool_name):
            return ToolResult(
                success=False,
                capability_name=tool_name,
                provider="unknown",
                error="Capability not found",
                execution_time=time.time() - start_time
            )

        # 2. Security Gate
        is_allowed = await permission_manager.validate(tool_name, params)
        if not is_allowed:
            return ToolResult(
                success=False,
                capability_name=tool_name,
                provider="local",
                error="Permission denied by backend security policy",
                execution_time=time.time() - start_time
            )

        # 3. Route to Provider (Local only for v0.4)
        result = await self.local_provider.execute(tool_name, params, context)
        
        # Enforce execution time tracking at the kernel level
        result.execution_time = time.time() - start_time
        return result

tool_manager = ToolManager()