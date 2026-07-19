import httpx
import time
import json
from typing import List, Dict, AsyncGenerator
from ai.providers.base import BaseProvider
from ai.provider_response import ProviderResponse
from ai.exceptions import ProviderUnavailableError
from config.settings import settings


class OllamaProvider(BaseProvider):
    """Provider implementation for local Ollama models."""

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self.timeout = settings.ollama_timeout_seconds

    async def generate_text(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> ProviderResponse:
        payload = {"model": self.model, "messages": messages, "stream": False}
        if tools:
            payload["tools"] = tools

        start_time = time.time()
        data = await self._make_request(f"{self.base_url}/api/chat", payload)
        latency = time.time() - start_time

        message = data.get("message", {})

        return ProviderResponse(
            text=message.get("content", "").strip(),
            tool_calls=message.get("tool_calls", []),
            latency=latency,
            provider="ollama",
            model=self.model,
        )

    async def generate_structured(
        self, messages: List[Dict], schema: Dict
    ) -> ProviderResponse:
        # Ollama uses format: "json"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "format": "json",
        }

        start_time = time.time()
        data = await self._make_request(f"{self.base_url}/api/chat", payload)
        latency = time.time() - start_time

        message = data.get("message", {})

        return ProviderResponse(
            text=message.get("content", "").strip(),
            latency=latency,
            provider="ollama",
            model=self.model,
        )

    async def stream_generate(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> AsyncGenerator[str, None]:
        payload = {"model": self.model, "messages": messages, "stream": True}
        if tools:
            payload["tools"] = tools

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST", f"{self.base_url}/api/chat", json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line:
                        chunk = json.loads(line)
                        if "message" in chunk and "content" in chunk["message"]:
                            yield chunk["message"]["content"]

    def get_provider_name(self) -> str:
        return "ollama"

    async def _make_request(self, url: str, payload: dict) -> dict:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.ConnectError:
            raise ProviderUnavailableError(
                f"Could not reach Ollama at {self.base_url}."
            )
