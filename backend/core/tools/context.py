from sqlalchemy.ext.asyncio import AsyncSession


class ExecutionContext:
    """
    Passed to every capability during execution.
    Future-proofed to hold memory references, agent state, etc.
    """

    def __init__(
        self,
        db: AsyncSession = None,
        conversation_id: str = None,
        user_id: str = "default",
    ):
        self.db = db
        self.conversation_id = conversation_id
        self.user_id = user_id
