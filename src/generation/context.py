from pathlib import Path

from src.models import MinimalSource


def extract_source_text(
    source: MinimalSource,
    project_root: Path,
) -> str:
    """Extract the original text corresponding to a source location."""

    file_path = project_root / source.file_path
    content = file_path.read_text(encoding="utf-8")

    start = source.first_character_index
    end = source.last_character_index

    if not 0 <= start <= end <= len(content):
        raise ValueError(f"Invalid source offsets: {source.file_path}")

    return content[start:end]
