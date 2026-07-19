from pydantic import BaseModel
from typing import Any, Optional, Dict


class ToolResult(BaseModel):
    """Standardized response object for every capability."""

    success: bool
    capability_name: str
    provider: str  # "local", "mcp", "api"
    data: Optional[Any] = None
    error: Optional[str] = None
    execution_time: float
    metadata: Optional[Dict[str, Any]] = {}
