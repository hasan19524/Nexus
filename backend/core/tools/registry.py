import importlib
import pkgutil
from typing import Dict
from core.tools.base_tool import BaseTool


class ToolRegistry:
    """The dictionary of truth. Auto-discovers capabilities."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool):
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered.")
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def list_schemas(self) -> list[dict]:
        """Returns JSON schemas for Ollama."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description,
                    "parameters": t.parameters,
                },
            }
            for t in self._tools.values()
        ]

    def discover_capabilities(self, package_name: str = "capabilities"):
        """Scans the capabilities folder and auto-imports tools."""
        print(f"[Nexus Kernel] Discovering capabilities in '{package_name}'...")
        try:
            package = importlib.import_module(package_name)
        except ImportError:
            print(f"[Nexus Kernel] No '{package_name}' directory found.")
            return

        for _, module_name, is_pkg in pkgutil.iter_modules(package.__path__):
            if is_pkg:
                try:
                    # Looks for capabilities/<name>/tool.py
                    module = importlib.import_module(
                        f"{package_name}.{module_name}.tool"
                    )
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (
                            isinstance(attr, type)
                            and issubclass(attr, BaseTool)
                            and attr is not BaseTool
                        ):
                            self.register(attr())  # Instantiate and register
                            print(
                                f"[Nexus Kernel] Registered capability: {attr().name}"
                            )
                except Exception as e:
                    print(
                        f"[Nexus Kernel] Failed to load capability '{module_name}': {e}"
                    )


tool_registry = ToolRegistry()
