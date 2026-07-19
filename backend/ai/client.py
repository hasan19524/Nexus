from ai.providers.base import BaseProvider
from ai.providers.zai_provider import ZaiProvider
from ai.providers.groq_provider import GroqProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.ollama_provider import OllamaProvider
from ai.provider_response import ProviderResponse
from ai.exceptions import RateLimitError, ProviderUnavailableError, AuthenticationError
from config.settings import settings
from typing import List, Dict, AsyncGenerator


class AIClient:
    """The unified AI client that owns the active provider and handles the fallback stack."""

    def __init__(self):
        # Build the provider stack based on availability (API keys present)
        self.provider_stack: List[BaseProvider] = []

        if settings.zai_api_key:
            self.provider_stack.append(ZaiProvider())
        if settings.groq_api_key:
            self.provider_stack.append(GroqProvider())
        if settings.gemini_api_key:
            self.provider_stack.append(GeminiProvider())

        # Always ensure Ollama is the last resort
        self.provider_stack.append(OllamaProvider())

        self.provider: BaseProvider = self.provider_stack[0]
        self.fallback_stack: List[BaseProvider] = self.provider_stack[1:]

        stack_names = " -> ".join([p.get_provider_name() for p in self.provider_stack])
        print(f"[AIClient] Provider Stack initialized: {stack_names}")

    async def generate_text(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> ProviderResponse:
        try:
            return await self.provider.generate_text(messages, tools)
        except (RateLimitError, ProviderUnavailableError, AuthenticationError) as e:
            if self.fallback_stack:
                failed_provider = self.provider.get_provider_name()
                self.provider = self.fallback_stack.pop(0)
                print(
                    f"\n[AIClient] {failed_provider} failed ({e}). Switching to {self.provider.get_provider_name()}..."
                )
                return await self.provider.generate_text(messages, tools)
            raise e

    async def generate_structured(
        self, messages: List[Dict], schema: Dict
    ) -> ProviderResponse:
        try:
            return await self.provider.generate_structured(messages, schema)
        except (RateLimitError, ProviderUnavailableError, AuthenticationError) as e:
            if self.fallback_stack:
                failed_provider = self.provider.get_provider_name()
                self.provider = self.fallback_stack.pop(0)
                print(
                    f"\n[AIClient] {failed_provider} failed ({e}). Switching to {self.provider.get_provider_name()}..."
                )
                return await self.provider.generate_structured(messages, schema)
            raise e

    async def stream_generate(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> AsyncGenerator[str, None]:
        try:
            async for chunk in self.provider.stream_generate(messages, tools):
                yield chunk
        except (RateLimitError, ProviderUnavailableError, AuthenticationError) as e:
            if self.fallback_stack:
                failed_provider = self.provider.get_provider_name()
                self.provider = self.fallback_stack.pop(0)
                print(
                    f"\n[AIClient] {failed_provider} stream failed ({e}). Switching to {self.provider.get_provider_name()}..."
                )
                async for chunk in self.provider.stream_generate(messages, tools):
                    yield chunk
            else:
                raise e


ai_client = AIClient()
