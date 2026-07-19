from data.pipeline.card_loader import load_cards, build_card_text
from data.embeddings.card_descriptions import build_detailed_card_description
from data.embeddings.build_index import build_index, load_index


def main():
    cards = load_cards(use_static=True)
    print(f"Loaded {len(cards)} cards\n")

    print("=== Sample Card Descriptions ===")
    for c in cards[:3]:
        print(build_card_text(c))
        print()

    print("=== Building FAISS Index ===")
    index, texts, name_to_id = build_index(cards)
    print(f"Index: {index.ntotal} cards x {index.d} dimensions\n")

    print("=== Available Cards ===")
    for name in sorted(name_to_id.keys()):
        print(f"  - {name}")

    print(f"\nTotal: {len(name_to_id)} cards indexed")


if __name__ == "__main__":
    main()
