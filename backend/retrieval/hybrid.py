from backend.config import RRF_K, HYBRID_TOP_K
from backend.retrieval.vector_store import VectorStore
from backend.retrieval.bm25 import BM25Retriever


def reciprocal_rank_fusion(
    results: list[list[tuple[int, float]]], k: int = RRF_K
) -> list[tuple[int, float]]:
    fused_scores: dict[int, float] = {}
    for rank_list in results:
        for rank, (doc_id, _) in enumerate(rank_list, start=1):
            fused_scores[doc_id] = fused_scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(fused_scores.items(), key=lambda x: -x[1])


class HybridRetriever:
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.bm25 = BM25Retriever(vector_store)

    def search(self, query: str, top_k: int = HYBRID_TOP_K) -> list[int]:
        bm25_results = self.bm25.search(query, top_k=top_k)
        dense_results = self.vector_store.search(query, top_k=top_k)
        fused = reciprocal_rank_fusion([bm25_results, dense_results], k=RRF_K)
        return [doc_id for doc_id, _ in fused[:top_k]]

    def get_card_name(self, doc_id: int) -> str:
        return self.vector_store.get_card_name(doc_id)
