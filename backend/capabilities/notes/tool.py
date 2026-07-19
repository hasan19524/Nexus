import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult
from core.retrieval.engine import retrieval_engine


class NotesTool(BaseTool):
    name = "notes"
    description = "Save a persistent note, idea, or architectural decision. Use this for temporary or project-specific thoughts rather than core user identity."
    parameters = {
        "type": "object",
        "properties": {
            "content": {
                "type": "string",
                "description": "The full text of the note or idea to save.",
            }
        },
        "required": ["content"],
    }

    async def execute(self, context: ExecutionContext, content: str) -> ToolResult:
        start_time = time.time()
        try:
            # Call the Retrieval Engine to ingest into 'persistent_notes'
            await retrieval_engine.ingest(
                text=content,
                collection_name="persistent_notes",
                source_type="user_explicit",
            )
            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data={"message": "Note saved successfully to persistent notes."},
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
