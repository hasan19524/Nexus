import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult
from core.retrieval.engine import retrieval_engine


class MemoryTool(BaseTool):
    name = "memory"
    description = "Save a critical, long-term fact or preference about the user to personal memory. Use this when the user says 'remember this', 'my preference is', or states a permanent fact."
    parameters = {
        "type": "object",
        "properties": {
            "content": {
                "type": "string",
                "description": "The exact fact or preference to remember.",
            }
        },
        "required": ["content"],
    }

    async def execute(self, context: ExecutionContext, content: str) -> ToolResult:
        start_time = time.time()
        try:
            # Call the Retrieval Engine to ingest into 'personal_memory'
            await retrieval_engine.ingest(
                text=content,
                collection_name="personal_memory",
                source_type="user_explicit",
            )
            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data={"message": "Memory saved successfully to long-term storage."},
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
