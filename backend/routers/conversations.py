from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_db
from services.conversation_service import get_conversations, get_conversation_messages
from schemas.conversation import ConversationOut, ConversationDetail
from database.models import Message

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationOut])
async def list_conversations(db: AsyncSession = Depends(get_db)):
    return await get_conversations(db)


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation_detail(conversation_id: str, db: AsyncSession = Depends(get_db)):
    from services.conversation_service import get_conversation_messages
    from database.models import Conversation
    from fastapi import HTTPException
    from sqlalchemy import select
    
    conv = await db.get(Conversation, conversation_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
        
    # EXCLUDE 'tool' messages from UI history
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .where(Message.role != "tool") 
        .order_by(Message.created_at.asc())
    )
    messages = result.scalars().all()
    return ConversationDetail(id=conv.id, title=conv.title, messages=messages)