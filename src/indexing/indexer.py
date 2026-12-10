import json
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from tqdm import tqdm

from src.indexing.markdown_chunker import chunk_markdown
from src.indexing.models import (IndexedChunk, InvertedIndex,
                                 ChunkId, TermFrequency)
from src.indexing.python_chunker import chunk_python
from src.indexing.tokenizer import tokenize


def build_index(
    corpus_root: Path,
    project_root: Path,
    max_chunk_size: int = 2000,
) -> InvertedIndex:
    """Build an inverted index from the source corpus."""

    if type(max_chunk_size) is not int or not 1 <= max_chunk_size <= 2000:
        raise ValueError("max_chunk_size must be between 1 and 2000")

    corpus_root = corpus_root.resolve()
    project_root = project_root.resolve()

    if not corpus_root.is_dir():
        raise ValueError(f"Corpus directory not found: {corpus_root}")

    if not corpus_root.is_relative_to(project_root):
        raise ValueError("Corpus directory must be inside project_root")

    extensions = {".py", ".md", ".markdown", ".txt"}

    files = sorted(
        path
        for path in corpus_root.rglob("*")
        if path.is_file() and path.suffix.lower() in extensions
    )

    chunks: list[IndexedChunk] = []
    postings: dict[str, list[tuple[ChunkId, TermFrequency]]] = {}

    for path in tqdm(files, desc="Indexing", unit="file"):
        content = path.read_text(encoding="utf-8")
        file_path = path.relative_to(project_root).as_posix()

        if path.suffix.lower() == ".py":
            file_chunks = chunk_python(
                content, file_path, max_chunk_size
            )
        else:
            file_chunks = chunk_markdown(
                content, file_path, max_chunk_size
            )

        for chunk in file_chunks:
            tokens = tokenize(chunk.text)
            chunk_id = len(chunks)

            chunks.append(
                IndexedChunk(
                    file_path=chunk.file_path,
                    first_character_index=chunk.start,
                    last_character_index=chunk.end,
                    token_count=len(tokens),
                )
            )

            for term, frequency in Counter(tokens).items():
                postings.setdefault(term, []).append(
                    (chunk_id, frequency)
                )

    return InvertedIndex(chunks=chunks, postings=postings)


def save_index(index: InvertedIndex, path: Path) -> None:
    """Save the inverted index as a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)

    stream = NamedTemporaryFile(
        dir=path.parent,
        encoding="utf-8",
        mode="w",
        delete=False,
    )
    temporary = Path(stream.name)

    try:
        with stream:
            stream.write(index.model_dump_json())

        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def load_index(path: Path) -> InvertedIndex:
    """Load and validate an index saved as JSON."""

    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    return InvertedIndex.model_validate(data)