from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_db
from schemas.chat import ChatRequest, ChatResponse
from services.conversation_service import (
    create_conversation,
    get_conversation_messages,
    save_message,
)
from services.prompt_builder import build_prompt
from config.settings import get_system_prompt
from managers.model_manager import model_manager
from core.tools.registry import tool_registry
from core.tools.manager import tool_manager
from core.tools.context import ExecutionContext
from core.retrieval.engine import retrieval_engine
from services.prompt_builder import build_prompt
import json
import re

router = APIRouter(prefix="/api", tags=["chat"])


def parse_text_for_tool_call(text: str) -> dict | None:
    """Fallback parser: catches when LLM outputs tool JSON as raw text or XML."""
    text = text.strip()

    # 1. Look for Qwen's <tool_call>{...}</tool_call> format
    match = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", text, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(1))
            if "name" in parsed and "arguments" in parsed:
                return parsed
        except json.JSONDecodeError:
            pass

    # 2. Look for raw JSON format
    match = re.search(r'\{.*"name".*:.*"arguments".*\}', text, re.DOTALL)
    if match:
        try:
            parsed = json.loads(match.group(0))
            if "name" in parsed and "arguments" in parsed:
                return parsed
        except json.JSONDecodeError:
            pass
    return None


def clean_response_text(text: str) -> str:
    """Remove any hallucinated tool XML tags and LaTeX from final response."""
    text = re.sub(r"<tool_call>.*?</tool_call>", "", text, flags=re.DOTALL).strip()
    text = re.sub(
        r"<tool_response>.*?</tool_response>", "", text, flags=re.DOTALL
    ).strip()
    text = text.replace("\\[", "").replace("\\]", "")
    text = text.replace("\\(", "").replace("\\)", "")
    return text


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: AsyncSession = Depends(get_db)):
    system_prompt = get_system_prompt()

    # 1. Get or Create Conversation
    if request.conversation_id:
        from database.models import Conversation

        conv = await db.get(Conversation, request.conversation_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        title = request.message[:50] + ("..." if len(request.message) > 50 else "")
        conv = await create_conversation(db, title)

    # 2. Save User Message
    await save_message(db, conv.id, "user", request.message)

    # 3. Retrieve Context & Build Initial Prompt
    history = await get_conversation_messages(db, conv.id)
    history_dicts = [{"role": m.role, "content": m.content} for m in history]
    history_dicts = history_dicts[:-1]  # Exclude the message we just saved
    
    # v0.5 & v0.6: Retrieve memories and project code SEPARATELY to prevent ranking collisions
    from core.workspace.manager import workspace_manager
    
    # 1. Always retrieve global memories
    memory_context = await retrieval_engine.search(request.message, top_k=3, collections=["personal_memory", "persistent_notes"])
    
    # 2. Retrieve project code if a workspace is active
    project_context = []
    active_project = workspace_manager.get_active_collection_name()
    if active_project:
        project_context = await retrieval_engine.search(request.message, top_k=3, collections=[active_project])
        
    # 3. Merge them (Memories + Code)
    retrieved_context_objs = memory_context + project_context
    
    messages = build_prompt(system_prompt, history_dicts, request.message, retrieved_context_objs)

    # 4. Get Available Tools
    tools_schema = tool_registry.list_schemas()

    # 5. The Agentic Loop
    max_iterations = 3
    ai_content = ""

    try:
        for _ in range(max_iterations):
            ai_response = await model_manager.generate(messages, tools=tools_schema)

            content = ai_response.text.strip()

            # Check if LLM wants to call a tool
            if ai_response.tool_calls:
                # Append the raw assistant message (Z.ai/Ollama expect this)
                messages.append({
                    "role": "assistant", 
                    "content": content, 
                    "tool_calls": ai_response.tool_calls
                })
                for tool_call in ai_response.tool_calls:
                    tool_name = tool_call["function"]["name"]
                    try:
                        raw_args = tool_call["function"]["arguments"]
                        # Ollama sometimes returns a dict instead of a string
                        if isinstance(raw_args, str):
                            tool_args = json.loads(raw_args)
                        elif isinstance(raw_args, dict):
                            tool_args = raw_args
                        else:
                            tool_args = {}
                    except (json.JSONDecodeError, TypeError):
                        tool_args = {}

                    context = ExecutionContext(db=db, conversation_id=str(conv.id))
                    result = await tool_manager.execute(tool_name, tool_args, context)
                    await save_message(db, conv.id, "tool", result.model_dump_json())
                    
                    # Simplify the tool response for the LLM to prevent looping
                    tool_response_content = result.data if result.success else f"Error: {result.error}"
                    messages.append(
                        {"role": "tool", "content": str(tool_response_content)}
                    )\

            # Fallback: Check if LLM output tool call as raw JSON text or XML
            elif (
                "<tool_call>" in content
                or content.startswith("{")
                or '"name"' in content
            ):
                parsed_tool = parse_text_for_tool_call(content)
                if parsed_tool:
                    tool_name = parsed_tool.get("name")
                    tool_args = parsed_tool.get("arguments", {})

                    context = ExecutionContext(db=db, conversation_id=str(conv.id))
                    result = await tool_manager.execute(tool_name, tool_args, context)
                    await save_message(db, conv.id, "tool", result.model_dump_json())

                    # Simplify the tool response and force a natural language response
                    tool_response_content = result.data if result.success else f"Error: {result.error}"
                    messages.append(
                        {"role": "assistant", "content": f"Executing tool: {tool_name}"}
                    )
                    messages.append(
                        {
                            "role": "user",
                            "content": f"System: The tool '{tool_name}' was executed successfully.\n\nTOOL RESULT:\n{tool_response_content}\n\nCRITICAL INSTRUCTION: You have already called the tool. Do NOT call it again. Write a natural language response to the user based on the tool result. Do NOT output JSON or XML tags.",
                        }
                    )
                else:
                    # It was JSON but not a tool call, treat as final response
                    ai_content = clean_response_text(content)
                    break
            else:
                # No tool call detected, this is the final natural language response
                ai_content = clean_response_text(content)
                break
        else:
            # If the loop finishes without a final response
            ai_content = "I attempted to use a tool but couldn't complete the task. Please try again."

    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

    # 6. Save Final AI Response
    await save_message(db, conv.id, "assistant", ai_content)

    return ChatResponse(
        conversation_id=conv.id,
        conversation_title=conv.title,
        role="assistant",
        content=ai_content,
    )
