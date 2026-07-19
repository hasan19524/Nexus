from datetime import datetime
import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class DateTimeTool(BaseTool):
    name = "datetime"
    description = "Get the current local date, time, and timezone information."
    parameters = {"type": "object", "properties": {}, "required": []}

    async def execute(self, context: ExecutionContext, **kwargs) -> ToolResult:
        start_time = time.time()
        try:
            now = datetime.now()
            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data={
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "timezone": time.tzname[0],
                },
                execution_time=time.time() - start_time,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="local",
                error=str(e),
                execution_time=time.time() - start_time,
            )
