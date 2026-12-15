from pathlib import Path

import fire  # type: ignore[import-untyped]

from src.indexing.indexer import build_index, save_index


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


def main() -> None:
    fire.Fire({"index": index})


if __name__ == "__main__":
    main()
