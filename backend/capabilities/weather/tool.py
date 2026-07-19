import httpx
import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class WeatherTool(BaseTool):
    name = "weather"
    description = "Get the current weather for a specific city using an external API."
    parameters = {
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "The name of the city to get weather for",
            }
        },
        "required": ["city"],
    }

    async def execute(self, context: ExecutionContext, city: str) -> ToolResult:
        start_time = time.time()
        try:
            # Using wttr.in for simple weather API without keys
            url = f"https://wttr.in/{city}?format=j1"
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.get(url)
                res.raise_for_status()
                data = res.json()

            current = data.get("current_condition", [{}])[0]
            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="api",
                data={
                    "temp_c": current.get("temp_C"),
                    "description": current.get("weatherDesc", [{}])[0].get("value"),
                    "humidity": current.get("humidity"),
                },
                execution_time=time.time() - start_time,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="api",
                error=str(e),
                execution_time=time.time() - start_time,
            )
