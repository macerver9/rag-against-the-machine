from pathlib import Path
from pydantic import ValidationError
from tqdm import tqdm

import fire  # type: ignore[import-untyped]
import json

from src.indexing.indexer import build_index, save_index, load_index
from src.retrieval import BM25
from src.generation.context import extract_source_text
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
        source = MinimalSource(
            file_path=chunk.file_path,
            first_character_index=chunk.first_character_index,
            last_character_index=chunk.last_character_index,
        )
        print("Content:")
        print(extract_source_text(source, Path.cwd()))
        print("-" * 80)


def search_dataset(
    dataset_path: str,
    k: int = 5,
    index_path: str = "data/processed/index.json",
    save_directory: str = "data/output/search_results",
) -> None:
    """Search all questions in a dataset using BM25."""

    if k < 1:
        raise SystemExit("k must be greater than 0")

    try:
        with Path(dataset_path).open(encoding="utf-8") as file:
            dataset = RagDataset.model_validate(json.load(file))

    except (
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        ValidationError,
    ) as error:
        raise SystemExit(f"Invalid dataset: {error}") from None

    try:
        index = load_index(Path(index_path))
    except (
        OSError,
        UnicodeError,
        json.JSONDecodeError,
        ValidationError,
    ) as error:
        raise SystemExit(f"Search failed: {error}") from None

    retriever = BM25(index)
    search_results: list[MinimalSearchResults] = []

    for question in tqdm(dataset.rag_questions):
        results = (
            retriever.search(question.question, k)
            if question.question.strip()
            else []
        )

        retrieved_sources = [
            MinimalSource(
                file_path=chunk.file_path,
                first_character_index=chunk.first_character_index,
                last_character_index=chunk.last_character_index,
            )
            for chunk, _score in results
        ]

        search_results.append(
            MinimalSearchResults(
                question_id=question.question_id,
                question=question.question,
                retrieved_sources=retrieved_sources,
            )
        )

    student_results = StudentSearchResults(
        search_results=search_results,
        k=k,
    )

    try:
        output_directory = Path(save_directory)
        output_directory.mkdir(parents=True, exist_ok=True)

        output_file = output_directory / Path(dataset_path).name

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
