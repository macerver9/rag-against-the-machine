
from src.indexing.chunk import Chunk
from src.indexing.python_parser import parse_python
from src.indexing.chunk import PythonBlock


def get_top_level_blocks(content: str) -> list[PythonBlock]:
    """Return blocks that are not nested inside other structures."""
    blocks = parse_python(content)
    top_level: list[PythonBlock] = []
    stack: list[PythonBlock] = []

    for block in blocks:
        while stack and block.start >= stack[-1].end:
            stack.pop()

        if not stack:
            top_level.append(block)

        stack.append(block)

    return top_level


def chunk_python(
    content: str,
    file_path: str,
    char_limit: int = 2000,
) -> list[Chunk]:
    """Split Python source into chunks without overlap."""
    if char_limit <= 0:
        raise ValueError("char_limit must be positive")

    blocks = get_top_level_blocks(content)
    boundaries = [block.start for block in blocks]

    chunks: list[Chunk] = []
    start = 0

    for end in [*boundaries, len(content)]:
        while start < end:
            stop = min(start + char_limit, end)

            if stop < end:
                newline = max(
                    content.rfind("\n", start, stop),
                    content.rfind("\r", start, stop),
                )

                if newline >= start:
                    stop = newline + 1

            chunks.append(
                Chunk(
                    file_path=file_path,
                    start=start,
                    end=stop,
                    text=content[start:stop],
                )
            )

            start = stop

    return chunks
