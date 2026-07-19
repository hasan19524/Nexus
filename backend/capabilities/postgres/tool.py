import time
from sqlalchemy import select
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult
from database.models import Conversation, Message


class PostgresTool(BaseTool):
    name = "postgres"
    description = "Query the Nexus PostgreSQL database. Can list past conversations or retrieve messages for a specific conversation."
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["list_conversations", "get_messages"],
                "description": "The database query action",
            },
            "conversation_id": {
                "type": "string",
                "description": "Required if action is get_messages",
            },
        },
        "required": ["action"],
    }

    async def execute(
        self, context: ExecutionContext, action: str, conversation_id: str = None
    ) -> ToolResult:
        start_time = time.time()
        try:
            if not context.db:
                raise Exception("Database session not available in context")

            if action == "list_conversations":
                result = await context.db.execute(
                    select(Conversation)
                    .order_by(Conversation.created_at.desc())
                    .limit(10)
                )
                convs = result.scalars().all()
                data = [{"id": str(c.id), "title": c.title} for c in convs]
            elif action == "get_messages":
                if not conversation_id:
                    raise Exception("conversation_id is required for get_messages")
                result = await context.db.execute(
                    select(Message)
                    .where(Message.conversation_id == conversation_id)
                    .order_by(Message.created_at.asc())
                )
                msgs = result.scalars().all()
                data = [{"role": m.role, "content": m.content} for m in msgs]
            else:
                raise Exception("Invalid action")

            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data=data,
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
