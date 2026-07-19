import os
from typing import List


class FileSelector:
    """Filters discovered files based on extension, size, and ignore rules."""

    SUPPORTED_EXTENSIONS = {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".java",
        ".cpp",
        ".c",
        ".cs",
        ".go",
        ".rs",
        ".php",
        ".html",
        ".css",
        ".scss",
        ".sql",
        ".json",
        ".yaml",
        ".yml",
        ".toml",
        ".xml",
        ".md",
    }

    SUPPORTED_FILENAMES = {
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        "README.md",
    }

    MAX_FILE_SIZE_MB = 2  # Skip files larger than 2MB to protect context window

    def filter(self, files: List[str]) -> List[str]:
        selected_files = []

        for file_path in files:
            try:
                # Check extension or specific filename
                _, ext = os.path.splitext(file_path)
                filename = os.path.basename(file_path)

                if (
                    ext.lower() not in self.SUPPORTED_EXTENSIONS
                    and filename not in self.SUPPORTED_FILENAMES
                ):
                    continue

                # Check file size
                size = os.path.getsize(file_path)
                if size > self.MAX_FILE_SIZE_MB * 1024 * 1024:
                    continue

                # Skip empty files
                if size == 0:
                    continue

                selected_files.append(file_path)
            except Exception:
                continue

        return selected_files


file_selector = FileSelector()
