import os
import time
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class FilesystemTool(BaseTool):
    name = "filesystem"
    description = "Read-only access to the local filesystem. Can list directories, read files, and get file metadata. Paths are relative to the project root."
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["list_directory", "read_file", "get_file_info"],
                "description": "The action to perform",
            },
            "path": {
                "type": "string",
                "description": "The relative path from the project root. Use '.' for the root directory.",
            },
        },
        "required": ["action", "path"],
    }

    async def execute(
        self, context: ExecutionContext, action: str, path: str
    ) -> ToolResult:
        start_time = time.time()
        try:
            # Resolve path relative to the Project Root (one level up from backend)
            PROJECT_ROOT = os.path.dirname(os.getcwd())

            if path == ".":
                abs_path = PROJECT_ROOT
            else:
                abs_path = os.path.abspath(os.path.join(PROJECT_ROOT, path))

            # Security: Ensure path doesn't escape the project root
            if not abs_path.startswith(PROJECT_ROOT):
                raise Exception(
                    "Access denied: Path is outside the Nexus project directory."
                )

            if action == "list_directory":
                if not os.path.isdir(abs_path):
                    raise Exception("Path is not a directory")
                files = os.listdir(abs_path)
                return ToolResult(
                    success=True,
                    capability_name=self.name,
                    provider="local",
                    data={"files": files},
                    execution_time=time.time() - start_time,
                )

            elif action == "read_file":
                if not os.path.isfile(abs_path):
                    raise Exception(f"File not found at path: {abs_path}")
                with open(abs_path, "r", encoding="utf-8") as f:
                    content = f.read()
                return ToolResult(
                    success=True,
                    capability_name=self.name,
                    provider="local",
                    data={"content": content[:5000]},
                    execution_time=time.time() - start_time,
                )

            elif action == "get_file_info":
                if not os.path.exists(abs_path):
                    raise Exception("Path does not exist")
                stat = os.stat(abs_path)
                return ToolResult(
                    success=True,
                    capability_name=self.name,
                    provider="local",
                    data={
                        "size_bytes": stat.st_size,
                        "is_dir": os.path.isdir(abs_path),
                    },
                    execution_time=time.time() - start_time,
                )
            else:
                raise Exception("Invalid action")

        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="local",
                error=str(e),
                execution_time=time.time() - start_time,
            )
