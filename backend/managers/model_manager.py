from ai.client import ai_client
from ai.provider_response import ProviderResponse


class ModelManager:
    """Delegates AI generation to the unified AIClient."""

    def __init__(self):
        self.ai = ai_client

    async def generate(
        self, messages: list[dict], tools: list[dict] = None
    ) -> ProviderResponse:
        return await self.ai.generate_text(messages, tools)

    async def generate_structured(
        self, messages: list[dict], schema: dict
    ) -> ProviderResponse:
        return await self.ai.generate_structured(messages, schema)


model_manager = ModelManager()
