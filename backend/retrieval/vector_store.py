import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from backend.config import INDEX_DIR
from data.embeddings.build_index import load_index, load_embedding_model


class VectorStore:
    def __init__(self):
        self.index, self.card_texts, self.name_to_id = load_index()
        self.id_to_name = {v: k for k, v in self.name_to_id.items()}
        self.model = load_embedding_model()

    def search(self, query: str, top_k: int = 20) -> list[tuple[int, float]]:
        query_vec = self.model.encode(query, normalize_embeddings=True)
        distances, indices = self.index.search(query_vec.reshape(1, -1), top_k)
        return [(idx, float(1.0 - distances[0][pos])) for pos, idx in enumerate(indices[0])]

    def get_card_name(self, doc_id: int) -> str:
        return self.id_to_name.get(doc_id, "unknown")

    def get_doc_id(self, card_name: str) -> int | None:
        return self.name_to_id.get(card_name)
