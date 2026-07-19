import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

from data.pipeline.card_loader import load_cards, Card
from data.embeddings.card_descriptions import build_embedding_text

INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "embeddings", "index_cache")
MODEL_NAME = "all-MiniLM-L6-v2"
INDEX_DIM = 384


def ensure_index_dir():
    os.makedirs(INDEX_DIR, exist_ok=True)


def build_index(cards: list[Card] | None = None) -> tuple[faiss.Index, list[str], dict[str, int]]:
    if cards is None:
        cards = load_cards()

    ensure_index_dir()

    model = SentenceTransformer(MODEL_NAME)
    card_texts = [build_embedding_text(c) for c in cards]
    embeddings = model.encode(card_texts, normalize_embeddings=True)

    index = faiss.IndexFlatIP(INDEX_DIM)
    index.add(embeddings)

    name_to_id = {c.name: i for i, c in enumerate(cards)}
    id_to_name = {i: c.name for i, c in enumerate(cards)}

    faiss.write_index(index, os.path.join(INDEX_DIR, "cards.index"))
    with open(os.path.join(INDEX_DIR, "id_to_name.pkl"), "wb") as f:
        pickle.dump(id_to_name, f)
    with open(os.path.join(INDEX_DIR, "name_to_id.pkl"), "wb") as f:
        pickle.dump(name_to_id, f)
    with open(os.path.join(INDEX_DIR, "card_texts.pkl"), "wb") as f:
        pickle.dump(card_texts, f)

    model.save(os.path.join(INDEX_DIR, "embedding_model"))

    return index, card_texts, name_to_id


def load_index() -> tuple[faiss.Index, list[str], dict[str, int]]:
    index = faiss.read_index(os.path.join(INDEX_DIR, "cards.index"))
    with open(os.path.join(INDEX_DIR, "id_to_name.pkl"), "rb") as f:
        id_to_name = pickle.load(f)
    with open(os.path.join(INDEX_DIR, "name_to_id.pkl"), "rb") as f:
        name_to_id = pickle.load(f)
    with open(os.path.join(INDEX_DIR, "card_texts.pkl"), "rb") as f:
        card_texts = pickle.load(f)
    return index, card_texts, name_to_id


def load_embedding_model() -> SentenceTransformer:
    model_path = os.path.join(INDEX_DIR, "embedding_model")
    if os.path.exists(model_path):
        return SentenceTransformer(model_path)
    return SentenceTransformer(MODEL_NAME)


if __name__ == "__main__":
    print("Building FAISS index from static card data...")
    index, card_texts, name_to_id = build_index()
    print(f"Index built: {index.ntotal} cards, dim={index.d}")
    print(f"Cards: {', '.join(name_to_id.keys())}")
