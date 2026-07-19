import json
from datetime import datetime
from managers.model_manager import model_manager


class MetadataGenerator:
    """Generates hybrid metadata (Backend + LLM) for ContextObjects."""

    async def generate(self, text: str) -> dict:
        # 1. Backend Deterministic Metadata
        backend_meta = {
            "title": text[:50] + ("..." if len(text) > 50 else ""),
            "summary": "",
            "tags": "",
            "project": "global",
            "importance": 3,
            "status": "active",
            "source_type": "user_explicit",
            "version": 1,
            "related_to": "",
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        # 2. LLM Semantic Metadata
        llm_meta = await self._get_llm_metadata(text)

        if llm_meta:
            backend_meta["title"] = str(llm_meta.get("title", backend_meta["title"]))
            backend_meta["summary"] = str(llm_meta.get("summary", ""))

            tags_list = llm_meta.get("tags", [])
            if isinstance(tags_list, list) and tags_list:
                backend_meta["tags"] = ",".join(str(t) for t in tags_list)

            try:
                backend_meta["importance"] = int(llm_meta.get("importance", 3))
            except (ValueError, TypeError):
                backend_meta["importance"] = 3

        return backend_meta

    async def _get_llm_metadata(self, text: str) -> dict | None:
        schema = {
            "title": "string (max 50 chars)",
            "summary": "string (1 concise sentence)",
            "tags": ["string", "string"],
            "importance": "integer (1-5)",
        }

        messages = [
            {
                "role": "system",
                "content": "You are a metadata extraction assistant. Extract metadata from the user's text strictly as JSON.",
            },
            {"role": "user", "content": text},
        ]

        try:
            # Use the new structured generation method
            response = await model_manager.generate_structured(messages, schema)
            parsed = json.loads(response.text)
            return parsed
        except Exception as e:
            print(f"[Metadata Generator] LLM failed: {e}")
            return None


metadata_generator = MetadataGenerator()
