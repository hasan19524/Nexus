from pydantic import BaseModel
from typing import Any, List, Optional


class ProviderResponse(BaseModel):
    """Standardized response object across all AI providers."""

    text: str = ""
    tool_calls: List[Any] = []
    latency: float
    tokens_in: int = 0
    tokens_out: int = 0
    estimated_cost: float = 0.0
    provider: str
    model: str
