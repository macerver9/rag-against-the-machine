from pathlib import Path

import fire  # type: ignore[import-untyped]

from src.indexing.indexer import build_index, save_index, load_index
from src.retrieval import BM25, get_chunk_text


def index(
    max_chunk_size: int = 2000,
    corpus_path: str = "data/raw",
    output_path: str = "data/processed/index.json",
) -> None:
    """Build and save the inverted index."""
    project_root = Path.cwd()

    inverted_index = build_index(
        Path(corpus_path),
        project_root,
        max_chunk_size,
    )

    save_index(inverted_index, Path(output_path))

    print(f"Index saved to {output_path}")


def search(
    query: str,
    k: int = 5,
    index_path: str = "data/processed/index.json",
) -> None:
    """Search the indexed corpus using BM25."""
    index = load_index(Path(index_path))
    retriever = BM25(index)
    results = retriever.search(query, k)

    for chunk, score in results:
        print(f"Score: {score:.4f}")
        print(f"File: {chunk.file_path}")
        print(
            f"Characters: "
            f"{chunk.first_character_index}-"
            f"{chunk.last_character_index}"
        )
        print("Content:")
        print(get_chunk_text(chunk))
        print("-" * 80)


def main() -> None:
    fire.Fire({
        "index": index,
        "search": search,
    })


if __name__ == "__main__":
    main()
