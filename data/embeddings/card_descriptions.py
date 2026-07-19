from data.pipeline.card_loader import Card, build_card_text

ALL_ROLES = [
    "win_condition", "spell", "building", "support", "cycle", "tank", "swarm"
]

ROLE_DESCRIPTIONS = {
    "win_condition": "Primary tower damage. The card your deck revolves around.",
    "spell": "Direct damage, swarm clear, or utility that can be cast anywhere.",
    "building": "Defensive structure that distracts and deals damage.",
    "support": "Behind-tank damage dealer. Provides sustained DPS.",
    "cycle": "Cheap card (1-2 elixir) used to cycle back to your win condition.",
    "tank": "High HP unit that absorbs damage for support troops.",
    "swarm": "Multiple low-HP units for high DPS or distraction.",
}

ARCHETYPE_NAMES = {
    "cycle": "Cycle decks use cheap cards to quickly return to their win condition.",
    "beatdown": "Beatdown decks build a large push behind a tank.",
    "control": "Control decks defend efficiently then counterpush.",
    "spell_bait": "Spell bait decks force the opponent to waste their spell.",
    "bridge_spam": "Bridge spam decks apply constant pressure at the bridge.",
    "siege": "Siege decks use buildings to attack the tower from your side.",
}


def build_detailed_card_description(card: Card) -> str:
    parts = [
        f"Name: {card.name}",
        f"Cost: {card.elixir} elixir",
        f"Rarity: {card.rarity}",
        f"Role: {card.role} — {ROLE_DESCRIPTIONS.get(card.role, '')}",
        f"Speed: {card.speed}",
        f"Target: {card.target}",
        f"Stats: {card.hitpoints} HP, {card.damage} damage, {card.dps} DPS",
        f"Range: {card.range_val}",
        f"Archetypes: {', '.join(card.archetypes)}",
    ]
    if card.evo_available:
        parts.append("Evolution available: this card has an evolved form.")
    if card.description:
        parts.append(f"Description: {card.description}")
    return "\n".join(parts)


def build_embedding_text(card: Card) -> str:
    return build_card_text(card)


def build_searchable_texts(cards: list[Card]) -> list[str]:
    return [build_card_text(c) for c in cards]


def build_detailed_texts(cards: list[Card]) -> list[str]:
    return [build_detailed_card_description(c) for c in cards]
