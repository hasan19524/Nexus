import os
from typing import List


class ProjectScanner:
    """Walks the filesystem to discover files, ignoring unnecessary directories."""

    IGNORE_DIRS = {
        ".git",
        "node_modules",
        ".venv",
        "dist",
        "build",
        "__pycache__",
        ".idea",
        ".vscode",
        "chroma_db_data",
    }

    def scan(self, root_path: str) -> List[str]:
        discovered_files = []

        for root, dirs, files in os.walk(root_path):
            # Modify dirs in-place to prevent walking ignored directories
            dirs[:] = [d for d in dirs if d not in self.IGNORE_DIRS]

            for file in files:
                full_path = os.path.join(root, file)
                discovered_files.append(full_path)

        return discovered_files


project_scanner = ProjectScanner()
