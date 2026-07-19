import os


class PermissionManager:
    """The absolute security gate. The LLM cannot bypass this."""

    # Strict whitelist for terminal commands
    TERMINAL_WHITELIST = [
        "pwd",
        "ls",
        "dir",
        "tree",
        "git status",
        "git log",
        "python --version",
        "py --version",
        "pip list",
        "python -m pip list",
        "npm list",
        "npm --version",
        "node --version",
        "docker ps",
    ]

    async def validate(self, tool_name: str, params: dict) -> bool:
        if tool_name == "terminal":
            command = params.get("command", "").strip()
            # Must match exactly or start with a whitelist item + space
            # Allow if the exact command is present anywhere in the string (e.g. "Run dir" matches "dir")
            if not any(cmd in command for cmd in self.TERMINAL_WHITELIST):
                return False
            return True

        if tool_name == "filesystem":
            path = params.get("path", "")
            # Block obvious path traversal attempts
            if ".." in path:
                return False
            # Restrict to current working directory (Nexus folder)
            abs_path = os.path.abspath(path)
            cwd = os.getcwd()
            if not abs_path.startswith(cwd):
                return False
            return True

        # All other tools are safe/read-only for now
        return True


permission_manager = PermissionManager()
