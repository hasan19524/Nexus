import asyncio
import os
import time
import sys
import platform
import re
from core.tools.base_tool import BaseTool
from core.tools.context import ExecutionContext
from core.tools.tool_result import ToolResult

class TerminalTool(BaseTool):
    name = "terminal"
    description = "Execute safe, read-only terminal commands from the project root. Supports: pwd, ls, dir, tree, git status, python --version, pip list, npm list, node --version, docker ps."
    parameters = {
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The exact terminal command to execute",
            }
        },
        "required": ["command"],
    }

    async def execute(self, context: ExecutionContext, command: str) -> ToolResult:
        start_time = time.time()
        try:
            PROJECT_ROOT = os.path.dirname(os.getcwd())
            
            # Extract the actual command using regex to avoid natural language words
            match = re.search(r'(pwd|ls|dir|tree|git status|git log|python --version|py --version|pip list|python -m pip list|npm list|npm --version|node --version|docker ps)', command, re.IGNORECASE)
            if not match:
                raise Exception(f"No safe command found in string: {command}")
                
            cmd_str = match.group(1).lower()
            
            # For python --version, just use sys.version directly (no subprocess needed)
            if cmd_str in ["python --version", "py --version"]:
                return ToolResult(
                    success=True, capability_name=self.name, provider="local",
                    data={"output": f"Python {sys.version}"},
                    execution_time=time.time() - start_time
                )
                
            # For pip list, use importlib.metadata (no subprocess needed)
            if cmd_str in ["pip list", "python -m pip list"]:
                from importlib.metadata import distributions
                packages = [f"{dist.metadata['Name']}=={dist.version}" for dist in distributions()]
                output = "\n".join(sorted(packages))
                if len(output) > 3000:
                    output = output[:3000] + "\n...[truncated]"
                return ToolResult(
                    success=True, capability_name=self.name, provider="local",
                    data={"output": output},
                    execution_time=time.time() - start_time
                )
                
            # For pwd/ls, just use os module (no subprocess needed)
            if cmd_str in ["pwd", "ls"]:
                files = os.listdir(PROJECT_ROOT)
                return ToolResult(
                    success=True, capability_name=self.name, provider="local",
                    data={"output": f"Path: {PROJECT_ROOT}\nFiles: {files}"},
                    execution_time=time.time() - start_time
                )
                
            # For dir on Windows
            if cmd_str == "dir" and os.name == 'nt':
                files = os.listdir(PROJECT_ROOT)
                file_list = []
                for f in files:
                    full_path = os.path.join(PROJECT_ROOT, f)
                    size = os.path.getsize(full_path) if os.path.isfile(full_path) else 0
                    file_list.append(f"{'<DIR>' if os.path.isdir(full_path) else f'{size:>10}'} {f}")
                output = f" Directory of {PROJECT_ROOT}\n\n" + "\n".join(file_list)
                return ToolResult(
                    success=True, capability_name=self.name, provider="local",
                    data={"output": output},
                    execution_time=time.time() - start_time
                )
            
            # For other commands, try subprocess as fallback
            proc = await asyncio.create_subprocess_exec(
                *cmd_str.split(),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=PROJECT_ROOT
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=15.0)
            
            output = stdout.decode('utf-8', errors='ignore').strip()
            err_output = stderr.decode('utf-8', errors='ignore').strip()
            
            full_output = output or err_output
            
            if len(full_output) > 3000:
                full_output = full_output[:3000] + "\n...[truncated]"
            
            if full_output:
                return ToolResult(
                    success=True, capability_name=self.name, provider="local",
                    data={"output": full_output},
                    execution_time=time.time() - start_time
                )
            else:
                return ToolResult(
                    success=False, capability_name=self.name, provider="local",
                    error="Command executed but returned no output.",
                    execution_time=time.time() - start_time
                )
                
        except asyncio.TimeoutError:
            return ToolResult(
                success=False, capability_name=self.name, provider="local",
                error="Command timed out after 15 seconds", execution_time=time.time() - start_time
            )
        except Exception as e:
            return ToolResult(
                success=False, capability_name=self.name, provider="local",
                error=str(e), execution_time=time.time() - start_time
            )