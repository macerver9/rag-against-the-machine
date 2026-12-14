from pydantic import BaseModel, Field

from typing import Annotated

from src.models import MinimalSource

ChunkId = Annotated[int, Field(ge=0)]
TermFrequency = Annotated[int, Field(gt=0)]


class IndexedChunk(MinimalSource):
    """Store chunk location and its token count."""

    token_count: int


class InvertedIndex(BaseModel):
    """Store chunks and inverted index postings."""

    chunks: list[IndexedChunk]
    postings: dict[str, list[tuple[ChunkId, TermFrequency]]]
