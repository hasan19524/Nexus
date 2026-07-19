from abc import ABC, abstractmethod
from typing import Any, Dict
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class BaseTool(ABC):
    """Every capability must inherit from this."""

    name: str
    description: str
    parameters: Dict[str, Any]  # JSON Schema for Ollama

    @abstractmethod
    async def execute(self, context: ExecutionContext, **kwargs) -> ToolResult:
        pass
