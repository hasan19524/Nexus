class CollectionSelector:
    """Decides which collections to search based on prompt rules."""

    def select(self, prompt: str) -> list[str]:
        prompt_lower = prompt.lower()
        collections = []

        # v0.5 Fix: ALWAYS search global memory, regardless of prompt content
        collections.append("personal_memory")
        collections.append("persistent_notes")

        # Rule: Knowledge domains (extensible, for future v0.6)
        if "fastapi" in prompt_lower:
            collections.append("knowledge_fastapi")
        if "react" in prompt_lower:
            collections.append("knowledge_react")
        if "python" in prompt_lower:
            collections.append("knowledge_python")
        if "nexus" in prompt_lower:
            collections.append("knowledge_nexus")

        return list(set(collections))  # Remove duplicates


collection_selector = CollectionSelector()
