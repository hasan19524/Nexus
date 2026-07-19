import re
from typing import List, Tuple


def chunk_code(text: str, file_path: str) -> List[Tuple[str, dict]]:
    """
    Heuristic chunking for source code.
    Splits around def, class, function, export, etc.
    Returns a list of (chunk_text, metadata) tuples.
    """
    # Regex to find logical boundaries
    # Matches: def, class, function, const, export, interface, @decorator
    pattern = r"(?=^\s*(def |class |function |const |export |interface |@))"

    # Split text, keeping the delimiter
    parts = re.split(pattern, text, flags=re.MULTILINE)

    chunks = []
    current_chunk = ""
    start_line = 1
    current_line = 1

    for part in parts:
        if not part.strip():
            continue

        # If this part starts with a keyword, it's a new boundary
        if re.match(r"^\s*(def |class |function |const |export |interface |@)", part):
            if current_chunk.strip():
                end_line = current_line - 1
                chunks.append(
                    (
                        current_chunk.strip(),
                        {
                            "file_path": file_path,
                            "start_line": start_line,
                            "end_line": end_line,
                        },
                    )
                )
            current_chunk = part
            start_line = current_line
        else:
            current_chunk += part

        current_line += part.count("\n")

    if current_chunk.strip():
        end_line = current_line - 1
        chunks.append(
            (
                current_chunk.strip(),
                {
                    "file_path": file_path,
                    "start_line": start_line,
                    "end_line": end_line,
                },
            )
        )

    # If no boundaries found, return the whole file as one chunk
    if not chunks:
        chunks.append(
            (
                text.strip(),
                {
                    "file_path": file_path,
                    "start_line": 1,
                    "end_line": text.count("\n") + 1,
                },
            )
        )

    return chunks


def chunk_markdown(text: str, file_path: str) -> List[Tuple[str, dict]]:
    """
    Heuristic chunking for Markdown.
    Splits by headings (## , ###).
    """
    pattern = r"(?=^#{1,3}\s)"
    parts = re.split(pattern, text, flags=re.MULTILINE)

    chunks = []
    current_line = 1
    for part in parts:
        if not part.strip():
            continue
        start_line = current_line
        current_line += part.count("\n")
        chunks.append(
            (
                part.strip(),
                {
                    "file_path": file_path,
                    "start_line": start_line,
                    "end_line": current_line - 1,
                },
            )
        )

    if not chunks:
        chunks.append(
            (
                text.strip(),
                {
                    "file_path": file_path,
                    "start_line": 1,
                    "end_line": text.count("\n") + 1,
                },
            )
        )

    return chunks


def chunk_text(text: str, file_path: str = "unknown") -> List[Tuple[str, dict]]:
    """Routes to the correct chunker based on file extension."""
    if file_path.endswith(".md"):
        return chunk_markdown(text, file_path)
    elif file_path.endswith(
        (".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rs")
    ):
        return chunk_code(text, file_path)
    else:
        # Fallback to simple paragraph chunking for JSON, YAML, etc.
        paragraphs = text.split("\n\n")
        return [
            (p.strip(), {"file_path": file_path, "start_line": 1, "end_line": 1})
            for p in paragraphs
            if p.strip()
        ]
