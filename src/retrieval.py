from src.indexing.models import InvertedIndex, IndexedChunk
from src.utils.tokenizer import tokenize

import math


class BM25:
    """Rank chunks using the BM25 algorithm."""

    def __init__(self, index: InvertedIndex) -> None:
        self.index = index
        self.n_documents = len(index.chunks)
        if self.n_documents == 0:
            raise ValueError("Cannot initialize BM25 with an empty index.")

        self.avgdl = (
            sum(chunk.token_count for chunk in index.chunks)
            / self.n_documents
        )

        self.df = {
            term: len(postings)
            for term, postings in index.postings.items()
        }

        self.k1 = 1.5
        self.b = 0.75

    def _calculate_idf(self, term: str) -> float:
        """Calculate the inverse document frequency of a term."""

        df = self.df.get(term, 0)

        return math.log(
            1 + (self.n_documents - df + 0.5) / (df + 0.5)
        )

    def _score_term(
            self,
            term: str,
            frequency: int,
            chunk_id: int,
    ) -> float:
        """Calculate the BM25 score of a term in a chunk"""
        dl = self.index.chunks[chunk_id].token_count
        idf = self._calculate_idf(term)

        length_norm = 1 - self.b + self.b * (dl / self.avgdl)

        tf_component = (
            frequency * (self.k1 + 1)
            / (frequency + self.k1 * length_norm)
        )

        return idf * tf_component

    def search(
        self,
        query: str,
        k: int = 5,
    ) -> list[tuple[IndexedChunk, float]]:
        """Retrieve the top-k chunks for a query"""

        if k < 1:
            raise ValueError("k must be bigger than 0")

        scores: dict[int, float] = {}
        terms = dict.fromkeys(tokenize(query))

        if not terms:
            raise ValueError("Query cannot be empty")

        for term in terms:
            postings = self.index.postings.get(term, [])

            for chunk_id, frequency in postings:
                score = self._score_term(term, frequency, chunk_id)

                scores[chunk_id] = scores.get(chunk_id, 0.0) + score

        ranked_scored = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        return [
            (self.index.chunks[chunk_id], score)
            for chunk_id, score in ranked_scored[:k]
        ]


def get_chunk_text(chunk: IndexedChunk) -> str:
    """Read the original text of an indexed chunk."""

    with open(f"{chunk.file_path}", "r", encoding="utf-8") as f:
        content = f.read()

    return content[chunk.first_character_index:chunk.last_character_index]
