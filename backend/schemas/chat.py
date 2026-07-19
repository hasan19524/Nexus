from pydantic import BaseModel
import uuid


class ChatRequest(BaseModel):
    message: str
    conversation_id: uuid.UUID | None = None


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    conversation_title: str
    role: str
    content: str
