
from src.indexing.chunk import Chunk
from src.indexing.python_parser import parse_python


def get_top_level_blocks(content: str):
    """Return blocks that are not nested inside other structures."""
    blocks = parse_python(content)
    top_level = []
    stack = []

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
    """Split Python source into contiguous chunks without overlap."""
    if char_limit <= 0:
        raise ValueError("char_limit must be positive")

    blocks = get_top_level_blocks(content)
    boundaries = [block.start for block in blocks]
    sections = [0, *boundaries, len(content)]

    chunks: list[Chunk] = []

    for section_start, section_end in zip(sections, sections[1:]):
        position = section_start

        while position < section_end:
            end = min(position + char_limit, section_end)

            if end < section_end:
                newline = content.rfind("\n", position, end)

                if newline >= position:
                    end = newline + 1

            chunks.append(
                Chunk(
                    file_path=file_path,
                    start=position,
                    end=end,
                    text=content[position:end],
                )
            )

            position = end

    return chunks
