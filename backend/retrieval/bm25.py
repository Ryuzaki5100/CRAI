import numpy as np
from rank_bm25 import BM25Okapi

from backend.retrieval.vector_store import VectorStore


class BM25Retriever:
    def __init__(self, vector_store: VectorStore):
        tokenized_corpus = [text.split() for text in vector_store.card_texts]
        self.bm25 = BM25Okapi(tokenized_corpus)
        self.vector_store = vector_store

    def search(self, query: str, top_k: int = 20) -> list[tuple[int, float]]:
        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        indices = np.argsort(scores)[::-1][:top_k]
        return [(int(idx), float(scores[idx])) for idx in indices]

    def get_card_name(self, doc_id: int) -> str:
        return self.vector_store.get_card_name(doc_id)
