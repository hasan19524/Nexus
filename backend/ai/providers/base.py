from abc import ABC, abstractmethod
from typing import List, Dict, Any, AsyncGenerator
from ai.provider_response import ProviderResponse


class BaseProvider(ABC):
    """Abstract base class for all AI providers."""

    @abstractmethod
    async def generate_text(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> ProviderResponse:
        pass

    @abstractmethod
    async def generate_structured(
        self, messages: List[Dict], schema: Dict
    ) -> ProviderResponse:
        pass

    @abstractmethod
    async def stream_generate(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> AsyncGenerator[str, None]:
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        pass
