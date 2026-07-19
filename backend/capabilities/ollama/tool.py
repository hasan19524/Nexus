import httpx
import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult
from config.settings import settings


class OllamaTool(BaseTool):
    name = "ollama"
    description = "Inspect the local Ollama instance. Can list installed models or check if Ollama is reachable."
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["list_models", "check_health"],
                "description": "The Ollama inspection action",
            }
        },
        "required": ["action"],
    }

    async def execute(self, context: ExecutionContext, action: str) -> ToolResult:
        start_time = time.time()
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                if action == "list_models":
                    res = await client.get(f"{settings.ollama_base_url}/api/tags")
                    res.raise_for_status()
                    models = [m["name"] for m in res.json().get("models", [])]
                    return ToolResult(
                        success=True,
                        capability_name=self.name,
                        provider="local",
                        data={"models": models, "active_model": settings.ollama_model},
                        execution_time=time.time() - start_time,
                    )
                elif action == "check_health":
                    res = await client.get(f"{settings.ollama_base_url}/api/tags")
                    return ToolResult(
                        success=True,
                        capability_name=self.name,
                        provider="local",
                        data={"reachable": res.status_code == 200},
                        execution_time=time.time() - start_time,
                    )
                else:
                    raise Exception("Invalid action")
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="local",
                error=str(e),
                execution_time=time.time() - start_time,
            )
