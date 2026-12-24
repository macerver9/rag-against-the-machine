from pathlib import Path
from pydantic import ValidationError
from tqdm import tqdm

import fire  # type: ignore[import-untyped]
import json

from src.indexing.indexer import build_index, save_index, load_index
from src.retrieval import BM25, get_chunk_text
from src.models import (
    RagDataset,
    StudentSearchResults,
    MinimalSearchResults,
    MinimalSource,
)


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
    try:
        index = load_index(Path(index_path))

    except (
            OSError, UnicodeError, json.JSONDecodeError, ValidationError
            ) as error:
        raise SystemExit(f"Search failed: {error}")

    retriever = BM25(index)

    try:
        results = retriever.search(query, k)

    except ValueError as error:
        print(f"Error: {error}")
        return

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


def search_dataset(
    dataset_path: str,
    k: int = 5,
    index_path: str = "data/processed/index.json",
    save_directory: str = "data/output/search_results",
) -> None:
    """Search all questions in a dataset using BM25"""

    if k < 1:
        raise ValueError("k must be greater than 0")

    dataset_file = Path(dataset_path)

    if not dataset_file.is_file():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    try:
        with dataset_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        dataset = RagDataset.model_validate(data)

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON: {error}") from error

    except ValidationError as error:
        raise ValueError(f"Invalid dataset format: {error}") from error

    try:
        index = load_index(Path(index_path))

    except (
            OSError, UnicodeError, json.JSONDecodeError, ValidationError
            ) as error:
        raise SystemExit(f"Search failed: {error}")

    retriever = BM25(index)

    search_results: list[MinimalSearchResults] = []

    for question in tqdm(dataset.rag_questions):
        if not question.question.strip():
            results = []
        else:
            results = retriever.search(question.question, k)

        retrieved_sources = [
            MinimalSource(
                file_path=chunk.file_path,
                first_character_index=chunk.first_character_index,
                last_character_index=chunk.last_character_index,
            )
            for chunk, _score in results
        ]

        search_result = MinimalSearchResults(
            question_id=question.question_id,
            question=question.question,
            retrieved_sources=retrieved_sources,
        )

        search_results.append(search_result)

    student_results = StudentSearchResults(
        search_results=search_results,
        k=k,
    )

    try:
        output_directory = Path(save_directory)
        output_directory.mkdir(parents=True, exist_ok=True)

        output_file = output_directory / dataset_file.name

        with output_file.open("w", encoding="utf-8") as file:
            file.write(student_results.model_dump_json(indent=4))
    except OSError as error:
        raise SystemExit(f"Could not save search results: {error}") from None


def main() -> None:
    fire.Fire({
        "index": index,
        "search": search,
        "search_dataset": search_dataset,
    })


if __name__ == "__main__":
    main()
