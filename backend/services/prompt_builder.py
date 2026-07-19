from typing import List, Dict
from schemas.context import ContextObject


def build_prompt(
    system_prompt: str,
    history: List[Dict],
    user_message: str,
    retrieved_context: List[ContextObject] = None,
) -> List[Dict]:
    """
    Pure function: ONLY builds the prompt array.
    Injects retrieved context into structured sections in the system prompt.
    """
    if retrieved_context is None:
        retrieved_context = []

    # Separate context by collection
    personal_memories = [
        ctx for ctx in retrieved_context if ctx.collection == "personal_memory"
    ]
    persistent_notes = [
        ctx for ctx in retrieved_context if ctx.collection == "persistent_notes"
    ]
    project_context = [
        ctx for ctx in retrieved_context if ctx.collection.startswith("project_")
    ]

    # Build structured system prompt
    full_system_prompt = f"""
====================================
SYSTEM
====================================
{system_prompt}
"""

    if personal_memories:
        full_system_prompt += "\n====================================\nPERSONAL MEMORY\n====================================\n"
        for ctx in personal_memories:
            full_system_prompt += f"- {ctx.content}\n"

    if persistent_notes:
        full_system_prompt += "\n====================================\nPERSISTENT NOTES\n====================================\n"
        for ctx in persistent_notes:
            full_system_prompt += f"- {ctx.content}\n"

    if project_context:
        full_system_prompt += "\n====================================\nPROJECT CONTEXT\n====================================\n"
        for ctx in project_context:
            full_system_prompt += f"- {ctx.content}\n"

    full_system_prompt += "\n====================================\nCURRENT CONVERSATION\n====================================\n"

    messages = [{"role": "system", "content": full_system_prompt.strip()}]

    # History comes from DB as objects, we extract role/content
    for msg in history:
        messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": user_message})

    return messages
