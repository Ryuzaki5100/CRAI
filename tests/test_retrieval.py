from data.pipeline.card_loader import load_cards
from data.embeddings.card_descriptions import build_searchable_texts
from data.embeddings.build_index import build_index


def test_hybrid_search_basic():
    cards = load_cards(use_static=True)
    texts = build_searchable_texts(cards)
    index, card_texts, name_to_id = build_index(cards)

    assert index.ntotal == len(cards)
    assert len(card_texts) == len(cards)
    assert len(name_to_id) == len(cards)


def test_name_to_id_mapping():
    cards = load_cards(use_static=True)
    _, _, name_to_id = build_index(cards)
    assert "Hog Rider" in name_to_id
    assert "Balloon" in name_to_id
    assert name_to_id["Hog Rider"] != name_to_id["Balloon"]
