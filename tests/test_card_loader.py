from data.pipeline.card_loader import load_cards, build_card_text, Card


def test_load_static_cards():
    cards = load_cards(use_static=True)
    assert len(cards) > 50, f"Expected >50 cards, got {len(cards)}"
    names = {c.name for c in cards}
    assert "Hog Rider" in names
    assert "Balloon" in names
    assert "Fireball" in names


def test_card_has_required_fields():
    cards = load_cards(use_static=True)
    for c in cards:
        assert c.name, "Card must have a name"
        assert c.elixir > 0, f"{c.name} must have positive elixir cost"
        assert c.role in (
            "win_condition", "spell", "building", "support", "cycle", "tank", "swarm"
        ), f"{c.name} has invalid role: {c.role}"
        assert c.rarity in ("Common", "Rare", "Epic", "Legendary", "Champion")


def test_build_card_text():
    card = Card(name="Hog Rider", elixir=4, rarity="Rare", role="win_condition",
                speed="Fast", target="Buildings", hitpoints=1400, damage=264,
                dps=88.0, range_val=0, archetypes=["cycle", "beatdown"])
    text = build_card_text(card)
    assert "Hog Rider" in text
    assert "4-elixir" in text
    assert "Rare" in text
    assert "win condition" in text
    assert "1400" in text
    assert "cycle" in text


def test_build_card_text_with_evo():
    card = Card(name="Evo Skeletons", elixir=1, rarity="Common", role="cycle",
                speed="Very Fast", target="Ground", hitpoints=67, damage=67,
                dps=67.0, range_val=0, archetypes=["cycle"], evo_available=True)
    text = build_card_text(card)
    assert "Can evolve" in text


def test_all_archetypes_covered():
    cards = load_cards(use_static=True)
    all_archetypes = set()
    for c in cards:
        all_archetypes.update(c.archetypes)
    expected = {"cycle", "beatdown", "control", "spell_bait", "bridge_spam", "siege"}
    for e in expected:
        assert e in all_archetypes, f"Missing archetype: {e}"


def test_role_distribution():
    cards = load_cards(use_static=True)
    for role in ("win_condition", "spell", "support", "cycle", "tank", "swarm", "building"):
        assert any(c.role == role for c in cards), f"No cards with role: {role}"
