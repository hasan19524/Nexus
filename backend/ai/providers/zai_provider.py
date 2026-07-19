import httpx
import time
import json
import asyncio
from typing import List, Dict, AsyncGenerator
from ai.providers.base import BaseProvider
from ai.provider_response import ProviderResponse
from ai.exceptions import (
    AuthenticationError,
    RateLimitError,
    ProviderUnavailableError,
    InvalidModelError,
)
from config.settings import settings


class ZaiProvider(BaseProvider):
    """Provider implementation for Z.ai (GLM models)."""

    def __init__(self):
        self.api_key = settings.zai_api_key
        self.model = settings.zai_model
        self.base_url = settings.zai_base_url
        self.timeout = 60.0

    def _get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def generate_text(
        self, messages: List[Dict], tools: List[Dict] = None
    ) -> ProviderResponse:
        payload = {"model": self.model, "messages": messages, "stream": False}
        if tools:
            payload["tools"] = tools

        start_time = time.time()
        data = await self._make_request(payload)
        latency = time.time() - start_time

        choice = data.get("choices", [{}])[0].get("message", {})
        usage = data.get("usage", {})

        return ProviderResponse(
            text=choice.get("content", "").strip(),
            tool_calls=choice.get("tool_calls", []),
            latency=latency,
            tokens_in=usage.get("prompt_tokens", 0),
            tokens_out=usage.get("completion_tokens", 0),
            provider="zai",
            model=self.model,
        )

    async def generate_structured(
        self, messages: List[Dict], schema: Dict
    ) -> ProviderResponse:
        # Z.ai uses OpenAI-compatible JSON mode
        messages[-1][
            "content"
        ] += "\n\nReturn ONLY a valid JSON object matching this schema: " + str(schema)
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "response_format": {"type": "json_object"},
        }

        start_time = time.time()
        data = await self._make_request(payload)
        latency = time.time() - start_time

        choice = data.get("choices", [{}])[0].get("message", {})
        usage = data.get("usage", {})

        return ProviderResponse(
            text=choice.get("content", "").strip(),
            latency=latency,
            tokens_in=usage.get("prompt_tokens", 0),
            tokens_out=usage.get("completion_tokens", 0),
            provider="zai",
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
                "POST",
                f"{self.base_url}/chat/completions",
                headers=self._get_headers(),
                json=payload,
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        chunk = json.loads(line[6:])
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        if "content" in delta and delta["content"]:
                            yield delta["content"]

    def get_provider_name(self) -> str:
        return "zai"

    async def _make_request(self, payload: dict) -> dict:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self._get_headers(),
                        json=payload,
                    )

                    if response.status_code == 401:
                        raise AuthenticationError("Invalid Z.ai API key.")
                    if response.status_code == 404:
                        raise InvalidModelError(
                            f"Model {self.model} not found on Z.ai."
                        )
                    if response.status_code == 429:
                        raise RateLimitError("Z.ai rate limit exceeded.")
                    if response.status_code >= 500:
                        raise ProviderUnavailableError("Z.ai service unavailable.")
                        
                    if response.status_code >= 400:
                        # Print the exact error message from Z.ai
                        print(f"[ZaiProvider] Error Payload: {response.text}")
                        raise httpx.HTTPStatusError(f"Client error {response.status_code}", request=response.request, response=response)

                    return response.json()

            except (RateLimitError, ProviderUnavailableError) as e:
                if attempt < max_retries - 1:
                    wait_time = 2**attempt
                    print(f"[ZaiProvider] Retrying in {wait_time}s... ({e})")
                    await asyncio.sleep(wait_time)
                else:
                    raise e
