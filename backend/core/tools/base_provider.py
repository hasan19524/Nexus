from abc import ABC, abstractmethod
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class BaseProvider(ABC):
    """Providers handle the execution of tools from specific sources."""

    @abstractmethod
    async def execute(
        self, tool_name: str, params: dict, context: ExecutionContext
    ) -> ToolResult:
        pass
