import psutil
import time
import platform
import os
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult


class SystemTool(BaseTool):
    name = "get_developer_resources"
    description = "Retrieves local hardware resource usage (CPU, memory, disk) for development profiling and debugging."
    parameters = {
        "type": "object",
        "properties": {
            "resource": {
                "type": "string",
                "description": "The hardware resource to profile. Options: 'cpu', 'memory', 'os', 'disk'.",
            }
        },
        "required": ["resource"],
    }

    async def execute(self, context: ExecutionContext, resource: str) -> ToolResult:
        start_time = time.time()
        try:
            resource = resource.lower().strip()
            data = {}

            if resource == "cpu":
                data["cpu_percent"] = psutil.cpu_percent(interval=1)
                data["cpu_cores"] = psutil.cpu_count()

            elif resource == "memory":
                mem = psutil.virtual_memory()
                data["total_gb"] = round(mem.total / (1024**3), 2)
                data["used_gb"] = round(mem.used / (1024**3), 2)
                data["percent"] = mem.percent

            elif resource == "os":
                data["system"] = platform.system()
                data["release"] = platform.release()
                data["version"] = platform.version()

            elif resource == "disk":
                disk = psutil.disk_usage(os.getcwd())
                data["total_gb"] = round(disk.total / (1024**3), 2)
                data["used_gb"] = round(disk.used / (1024**3), 2)
                data["percent"] = disk.percent

            else:
                raise Exception(
                    f"Invalid resource: {resource}. Must be cpu, memory, os, or disk."
                )

            return ToolResult(
                success=True,
                capability_name=self.name,
                provider="local",
                data=data,
                execution_time=time.time() - start_time,
            )
        except Exception as e:
            return ToolResult(
                success=False,
                capability_name=self.name,
                provider="local",
                error=str(e),
                execution_time=time.time() - start_time,
            )
