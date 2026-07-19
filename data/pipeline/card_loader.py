import os
import time
import json
import requests
from typing import Any
from dataclasses import dataclass, field, asdict


API_BASE = "https://api.clashroyale.com/v1"
CR_API_BASE = "https://cr-api.com/api"
CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "card_cache.json")


@dataclass
class Card:
    name: str
    elixir: int
    hitpoints: int = 0
    damage: int = 0
    dps: float = 0.0
    range_val: int = 0
    speed: str = "Medium"
    target: str = "Ground"
    rarity: str = "Common"
    role: str = "support"
    description: str = ""
    evo_available: bool = False
    archetypes: list[str] = field(default_factory=list)


def fetch_from_official_api(api_key: str) -> list[Card]:
    headers = {"Authorization": f"Bearer {api_key}"}
    resp = requests.get(f"{API_BASE}/cards", headers=headers, timeout=15)
    resp.raise_for_status()
    raw = resp.json()
    cards: list[Card] = []
    for item in raw.get("items", []):
        card = Card(
            name=item["name"],
            elixir=item.get("elixir", 0),
            rarity=item.get("rarity", "Common"),
            description=item.get("description", ""),
        )
        icon_urls = item.get("iconUrls", {})
        cards.append(card)
    return cards


def fetch_from_cr_api() -> list[Card]:
    resp = requests.get(f"{CR_API_BASE}/cards", timeout=15)
    if resp.status_code == 404:
        resp = requests.get(f"{CR_API_BASE}/card", timeout=15)
    resp.raise_for_status()
    raw = resp.json()
    cards: list[Card] = []
    raw_cards = raw if isinstance(raw, list) else raw.get("data", raw.get("cards", []))
    for item in raw_cards:
        stat = item.get("stats", item)
        card = Card(
            name=item.get("name", ""),
            elixir=stat.get("elixir", stat.get("cost", 0)),
            hitpoints=stat.get("hitpoints", stat.get("hp", 0)),
            damage=stat.get("damage", 0),
            dps=stat.get("dps", 0.0),
            range_val=stat.get("range", stat.get("rangeVal", 0)),
            speed=stat.get("speed", "Medium"),
            target=stat.get("target", "Ground"),
            rarity=item.get("rarity", "Common"),
            description=item.get("description", ""),
        )
        cards.append(card)
    return cards


STATIC_CARD_DB: list[dict[str, Any]] = [
    {"name": "Knight", "elixir": 3, "hitpoints": 1399, "damage": 168, "dps": 168, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "support", "archetypes": ["cycle", "control"]},
    {"name": "Archers", "elixir": 3, "hitpoints": 260, "damage": 78, "dps": 78, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "support", "archetypes": ["cycle", "control"]},
    {"name": "Goblins", "elixir": 2, "hitpoints": 195, "damage": 66, "dps": 99, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Spear Goblins", "elixir": 2, "hitpoints": 195, "damage": 50, "dps": 50, "range_val": 5, "speed": "Very Fast", "target": "Air & Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Skeletons", "elixir": 1, "hitpoints": 67, "damage": 67, "dps": 67, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle"]},
    {"name": "Ice Spirit", "elixir": 1, "hitpoints": 190, "damage": 0, "dps": 0, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle"]},
    {"name": "Fire Spirit", "elixir": 1, "hitpoints": 91, "damage": 130, "dps": 130, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Zap", "elixir": 2, "hitpoints": 0, "damage": 159, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "spell", "archetypes": ["cycle", "control", "beatdown"]},
    {"name": "Log", "elixir": 2, "hitpoints": 0, "damage": 240, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Legendary", "role": "spell", "archetypes": ["cycle", "control"]},
    {"name": "Arrows", "elixir": 3, "hitpoints": 0, "damage": 243, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "spell", "archetypes": ["control", "spell_bait"]},
    {"name": "Fireball", "elixir": 4, "hitpoints": 0, "damage": 325, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "spell", "archetypes": ["control", "beatdown"]},
    {"name": "Poison", "elixir": 4, "hitpoints": 0, "damage": 80, "dps": 20, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["control", "beatdown"]},
    {"name": "Rocket", "elixir": 6, "hitpoints": 0, "damage": 648, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "spell", "archetypes": ["control", "siege"]},
    {"name": "Lightning", "elixir": 6, "hitpoints": 0, "damage": 650, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["beatdown"]},
    {"name": "Barbarian Barrel", "elixir": 2, "hitpoints": 0, "damage": 156, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "spell", "archetypes": ["cycle", "control"]},
    {"name": "Snowball", "elixir": 1, "hitpoints": 0, "damage": 91, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "spell", "archetypes": ["cycle"]},
    {"name": "Hog Rider", "elixir": 4, "hitpoints": 1400, "damage": 264, "dps": 88, "range_val": 0, "speed": "Fast", "target": "Buildings", "rarity": "Rare", "role": "win_condition", "archetypes": ["cycle", "control", "bridge_spam"]},
    {"name": "Balloon", "elixir": 5, "hitpoints": 1050, "damage": 520, "dps": 130, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["cycle", "beatdown"]},
    {"name": "Golem", "elixir": 8, "hitpoints": 4256, "damage": 226, "dps": 75, "range_val": 0, "speed": "Slow", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["beatdown"]},
    {"name": "Giant", "elixir": 5, "hitpoints": 3185, "damage": 184, "dps": 61, "range_val": 0, "speed": "Slow", "target": "Buildings", "rarity": "Rare", "role": "tank", "archetypes": ["beatdown"]},
    {"name": "P.E.K.K.A", "elixir": 7, "hitpoints": 3350, "damage": 575, "dps": 230, "range_val": 0, "speed": "Slow", "target": "Ground", "rarity": "Epic", "role": "tank", "archetypes": ["bridge_spam", "control"]},
    {"name": "Mega Knight", "elixir": 7, "hitpoints": 3300, "damage": 222, "dps": 111, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Legendary", "role": "tank", "archetypes": ["bridge_spam", "control"]},
    {"name": "Miner", "elixir": 3, "hitpoints": 1000, "damage": 144, "dps": 96, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Legendary", "role": "win_condition", "archetypes": ["cycle", "control", "beatdown"]},
    {"name": "Goblin Barrel", "elixir": 3, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["spell_bait"]},
    {"name": "Graveyard", "elixir": 5, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Legendary", "role": "win_condition", "archetypes": ["control", "beatdown"]},
    {"name": "X-Bow", "elixir": 6, "hitpoints": 1330, "damage": 20, "dps": 100, "range_val": 11.5, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "win_condition", "archetypes": ["siege"]},
    {"name": "Mortar", "elixir": 4, "hitpoints": 800, "damage": 167, "dps": 56, "range_val": 11, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "win_condition", "archetypes": ["siege", "cycle"]},
    {"name": "Royal Giant", "elixir": 6, "hitpoints": 2544, "damage": 150, "dps": 100, "range_val": 5, "speed": "Slow", "target": "Buildings", "rarity": "Common", "role": "win_condition", "archetypes": ["beatdown"]},
    {"name": "Musketeer", "elixir": 4, "hitpoints": 598, "damage": 167, "dps": 119, "range_val": 6, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["cycle", "control", "beatdown"]},
    {"name": "Wizard", "elixir": 5, "hitpoints": 598, "damage": 234, "dps": 156, "range_val": 5.5, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["beatdown"]},
    {"name": "Baby Dragon", "elixir": 4, "hitpoints": 800, "damage": 100, "dps": 83, "range_val": 3.5, "speed": "Fast", "target": "Air & Ground", "rarity": "Epic", "role": "support", "archetypes": ["beatdown"]},
    {"name": "Executioner", "elixir": 5, "hitpoints": 700, "damage": 300, "dps": 100, "range_val": 4.5, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "support", "archetypes": ["control"]},
    {"name": "Electro Wizard", "elixir": 4, "hitpoints": 500, "damage": 180, "dps": 129, "range_val": 5, "speed": "Fast", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["control", "bridge_spam"]},
    {"name": "Ice Wizard", "elixir": 3, "hitpoints": 600, "damage": 56, "dps": 40, "range_val": 5.5, "speed": "Medium", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["control"]},
    {"name": "Princess", "elixir": 3, "hitpoints": 216, "damage": 82, "dps": 55, "range_val": 9, "speed": "Medium", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["spell_bait", "control"]},
    {"name": "Dart Goblin", "elixir": 3, "hitpoints": 216, "damage": 80, "dps": 114, "range_val": 6.5, "speed": "Very Fast", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["spell_bait", "bridge_spam"]},
    {"name": "Flying Machine", "elixir": 4, "hitpoints": 400, "damage": 120, "dps": 100, "range_val": 6, "speed": "Fast", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["bridge_spam"]},
    {"name": "Magic Archer", "elixir": 4, "hitpoints": 400, "damage": 110, "dps": 73, "range_val": 7, "speed": "Medium", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["control"]},
    {"name": "Lumberjack", "elixir": 4, "hitpoints": 900, "damage": 200, "dps": 200, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Legendary", "role": "support", "archetypes": ["cycle", "beatdown"]},
    {"name": "Freeze", "elixir": 4, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["cycle", "beatdown"]},
    {"name": "Tesla", "elixir": 4, "hitpoints": 420, "damage": 91, "dps": 152, "range_val": 6, "speed": "Fast", "target": "Air & Ground", "rarity": "Common", "role": "building", "archetypes": ["cycle", "control", "siege"]},
    {"name": "Inferno Tower", "elixir": 5, "hitpoints": 880, "damage": 35, "dps": 240, "range_val": 6, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "building", "archetypes": ["control", "beatdown"]},
    {"name": "Cannon", "elixir": 3, "hitpoints": 420, "damage": 54, "dps": 108, "range_val": 5.5, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "building", "archetypes": ["cycle"]},
    {"name": "Goblin Hut", "elixir": 5, "hitpoints": 600, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["spell_bait", "beatdown"]},
    {"name": "Tombstone", "elixir": 3, "hitpoints": 380, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["control", "cycle"]},
    {"name": "Skeleton Army", "elixir": 3, "hitpoints": 67, "damage": 67, "dps": 67, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Epic", "role": "swarm", "archetypes": ["spell_bait", "control"]},
    {"name": "Minion Horde", "elixir": 5, "hitpoints": 190, "damage": 76, "dps": 114, "range_val": 2, "speed": "Fast", "target": "Air & Ground", "rarity": "Common", "role": "swarm", "archetypes": ["beatdown", "bridge_spam"]},
    {"name": "Goblin Gang", "elixir": 3, "hitpoints": 195, "damage": 66, "dps": 99, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "swarm", "archetypes": ["spell_bait", "bridge_spam"]},
    {"name": "Bats", "elixir": 2, "hitpoints": 67, "damage": 67, "dps": 67, "range_val": 0, "speed": "Very Fast", "target": "Air & Ground", "rarity": "Common", "role": "swarm", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Minions", "elixir": 3, "hitpoints": 190, "damage": 76, "dps": 114, "range_val": 2, "speed": "Fast", "target": "Air & Ground", "rarity": "Common", "role": "swarm", "archetypes": ["beatdown", "cycle"]},
    {"name": "Heal Spirit", "elixir": 1, "hitpoints": 430, "damage": 0, "dps": 0, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle", "beatdown"]},
    {"name": "Elixir Collector", "elixir": 6, "hitpoints": 880, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["beatdown"]},
    {"name": "Giant Skeleton", "elixir": 6, "hitpoints": 2000, "damage": 120, "dps": 86, "range_val": 0, "speed": "Slow", "target": "Ground", "rarity": "Epic", "role": "tank", "archetypes": ["control"]},
    {"name": "Wall Breakers", "elixir": 2, "hitpoints": 200, "damage": 264, "dps": 220, "range_val": 0, "speed": "Very Fast", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["bridge_spam", "cycle"]},
    {"name": "Rascals", "elixir": 5, "hitpoints": 300, "damage": 67, "dps": 67, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "swarm", "archetypes": ["spell_bait"]},
    {"name": "Royal Ghost", "elixir": 4, "hitpoints": 700, "damage": 168, "dps": 120, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Legendary", "role": "tank", "archetypes": ["bridge_spam", "control"]},
    {"name": "Bandit", "elixir": 3, "hitpoints": 600, "damage": 160, "dps": 114, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Legendary", "role": "support", "archetypes": ["bridge_spam", "cycle"]},
    {"name": "Royal Recruits", "elixir": 7, "hitpoints": 400, "damage": 67, "dps": 67, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "swarm", "archetypes": ["bridge_spam"]},
    {"name": "Three Musketeers", "elixir": 9, "hitpoints": 598, "damage": 167, "dps": 119, "range_val": 6, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "win_condition", "archetypes": ["beatdown", "spell_bait"]},
    {"name": "Battle Ram", "elixir": 4, "hitpoints": 800, "damage": 212, "dps": 151, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["bridge_spam"]},
    {"name": "Ram Rider", "elixir": 5, "hitpoints": 1000, "damage": 160, "dps": 106, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Legendary", "role": "win_condition", "archetypes": ["control", "bridge_spam"]},
    {"name": "Inferno Dragon", "elixir": 4, "hitpoints": 800, "damage": 35, "dps": 295, "range_val": 3.5, "speed": "Fast", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["beatdown", "control"]},
    {"name": "Sparky", "elixir": 6, "hitpoints": 1300, "damage": 1100, "dps": 275, "range_val": 4.5, "speed": "Slow", "target": "Ground", "rarity": "Legendary", "role": "win_condition", "archetypes": ["beatdown", "control"]},
    {"name": "Electro Dragon", "elixir": 5, "hitpoints": 700, "damage": 80, "dps": 57, "range_val": 3.5, "speed": "Fast", "target": "Air & Ground", "rarity": "Epic", "role": "support", "archetypes": ["beatdown"]},
    {"name": "Electro Giant", "elixir": 7, "hitpoints": 3200, "damage": 120, "dps": 60, "range_val": 0, "speed": "Slow", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["beatdown"]},
    {"name": "Goblin Drill", "elixir": 4, "hitpoints": 600, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["spell_bait", "control"]},
    {"name": "Skeleton King", "elixir": 4, "hitpoints": 1600, "damage": 140, "dps": 100, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Champion", "role": "tank", "archetypes": ["control", "beatdown"]},
    {"name": "Golden Knight", "elixir": 5, "hitpoints": 1600, "damage": 140, "dps": 87, "range_val": 0, "speed": "Fast", "target": "Ground", "rarity": "Champion", "role": "tank", "archetypes": ["bridge_spam"]},
    {"name": "Mighty Miner", "elixir": 4, "hitpoints": 1100, "damage": 140, "dps": 93, "range_val": 0, "speed": "Fast", "target": "Ground", "rarity": "Champion", "role": "tank", "archetypes": ["control"]},
    {"name": "Archer Queen", "elixir": 5, "hitpoints": 850, "damage": 205, "dps": 146, "range_val": 5, "speed": "Fast", "target": "Air & Ground", "rarity": "Champion", "role": "support", "archetypes": ["cycle", "control"]},
    {"name": "Little Prince", "elixir": 3, "hitpoints": 550, "damage": 130, "dps": 93, "range_val": 5, "speed": "Fast", "target": "Air & Ground", "rarity": "Champion", "role": "support", "archetypes": ["cycle", "control"]},
    {"name": "Dagger Duchess", "elixir": 3, "hitpoints": 750, "damage": 100, "dps": 100, "range_val": 5, "speed": "Fast", "target": "Air & Ground", "rarity": "Champion", "role": "support", "archetypes": ["control"]},
    {"name": "Phoenix", "elixir": 5, "hitpoints": 650, "damage": 95, "dps": 79, "range_val": 2, "speed": "Fast", "target": "Air & Ground", "rarity": "Legendary", "role": "support", "archetypes": ["beatdown", "control"]},
    {"name": "Monk", "elixir": 5, "hitpoints": 1300, "damage": 150, "dps": 94, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Champion", "role": "tank", "archetypes": ["beatdown"]},
    {"name": "Cannon Cart", "elixir": 5, "hitpoints": 600, "damage": 110, "dps": 157, "range_val": 4.5, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "support", "archetypes": ["control"]},
    {"name": "Hunter", "elixir": 4, "hitpoints": 600, "damage": 60, "dps": 86, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "support", "archetypes": ["control", "bridge_spam"]},
    {"name": "Mega Minion", "elixir": 3, "hitpoints": 500, "damage": 180, "dps": 129, "range_val": 2, "speed": "Fast", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["beatdown", "bridge_spam"]},
    {"name": "Night Witch", "elixir": 4, "hitpoints": 750, "damage": 160, "dps": 114, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Legendary", "role": "support", "archetypes": ["beatdown"]},
    {"name": "Witch", "elixir": 5, "hitpoints": 750, "damage": 80, "dps": 57, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["beatdown", "control"]},
    {"name": "Bowler", "elixir": 5, "hitpoints": 800, "damage": 170, "dps": 85, "range_val": 4.5, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "support", "archetypes": ["control"]},
    {"name": "Dark Prince", "elixir": 4, "hitpoints": 770, "damage": 168, "dps": 120, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "support", "archetypes": ["beatdown", "bridge_spam"]},
    {"name": "Prince", "elixir": 5, "hitpoints": 1100, "damage": 246, "dps": 148, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "support", "archetypes": ["bridge_spam", "beatdown"]},
    {"name": "Valkyrie", "elixir": 4, "hitpoints": 1100, "damage": 120, "dps": 86, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "tank", "archetypes": ["control", "beatdown"]},
    {"name": "Mini P.E.K.K.A", "elixir": 4, "hitpoints": 900, "damage": 380, "dps": 271, "range_val": 0, "speed": "Fast", "target": "Ground", "rarity": "Rare", "role": "support", "archetypes": ["control", "bridge_spam"]},
    {"name": "Royal Hogs", "elixir": 5, "hitpoints": 520, "damage": 55, "dps": 39, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Common", "role": "win_condition", "archetypes": ["bridge_spam"]},
    {"name": "Goblin Cage", "elixir": 4, "hitpoints": 600, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["control"]},
    {"name": "Earthquake", "elixir": 3, "hitpoints": 0, "damage": 175, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "spell", "archetypes": ["cycle", "beatdown"]},
    {"name": "Rage", "elixir": 2, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["beatdown", "bridge_spam"]},
    {"name": "Clone", "elixir": 3, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["beatdown"]},
    {"name": "Mirror", "elixir": 2, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["cycle", "beatdown"]},
    {"name": "Tornado", "elixir": 3, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Epic", "role": "spell", "archetypes": ["control"]},
    {"name": "Goblin Giant", "elixir": 6, "hitpoints": 1800, "damage": 100, "dps": 50, "range_val": 0, "speed": "Slow", "target": "Buildings", "rarity": "Epic", "role": "tank", "archetypes": ["beatdown"]},
    {"name": "Evo Skeletons", "elixir": 1, "hitpoints": 67, "damage": 67, "dps": 67, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle"], "evo_available": True},
    {"name": "Evo Firecracker", "elixir": 3, "hitpoints": 400, "damage": 100, "dps": 100, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "support", "archetypes": ["cycle", "spell_bait"], "evo_available": True},
    {"name": "Firecracker", "elixir": 3, "hitpoints": 400, "damage": 100, "dps": 100, "range_val": 5, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "support", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Bomber", "elixir": 2, "hitpoints": 216, "damage": 150, "dps": 100, "range_val": 4.5, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "support", "archetypes": ["cycle"]},
    {"name": "Elixir Golem", "elixir": 3, "hitpoints": 1300, "damage": 60, "dps": 40, "range_val": 0, "speed": "Slow", "target": "Buildings", "rarity": "Rare", "role": "tank", "archetypes": ["beatdown"]},
    {"name": "Skeleton Dragons", "elixir": 4, "hitpoints": 330, "damage": 100, "dps": 83, "range_val": 3, "speed": "Fast", "target": "Air & Ground", "rarity": "Common", "role": "support", "archetypes": ["beatdown"]},
    {"name": "Zappies", "elixir": 4, "hitpoints": 270, "damage": 80, "dps": 57, "range_val": 4.5, "speed": "Medium", "target": "Air & Ground", "rarity": "Rare", "role": "support", "archetypes": ["control", "bridge_spam"]},
    {"name": "Barbarians", "elixir": 5, "hitpoints": 400, "damage": 134, "dps": 96, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "swarm", "archetypes": ["beatdown", "control"]},
    {"name": "Elite Barbarians", "elixir": 6, "hitpoints": 500, "damage": 220, "dps": 220, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "win_condition", "archetypes": ["bridge_spam"]},
    {"name": "Goblins (Dagger)", "elixir": 2, "hitpoints": 195, "damage": 66, "dps": 99, "range_val": 0, "speed": "Very Fast", "target": "Ground", "rarity": "Common", "role": "cycle", "archetypes": ["cycle", "spell_bait"]},
    {"name": "Guards", "elixir": 3, "hitpoints": 165, "damage": 65, "dps": 65, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Epic", "role": "swarm", "archetypes": ["control"]},
    {"name": "Royal Delivery", "elixir": 3, "hitpoints": 0, "damage": 168, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Common", "role": "spell", "archetypes": ["control"]},
    {"name": "Giant Snowball", "elixir": 2, "hitpoints": 0, "damage": 91, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Air & Ground", "rarity": "Common", "role": "spell", "archetypes": ["cycle"]},
    {"name": "Barbarian Hut", "elixir": 7, "hitpoints": 800, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["beatdown"]},
    {"name": "Furnace", "elixir": 4, "hitpoints": 600, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Ground", "rarity": "Rare", "role": "building", "archetypes": ["spell_bait", "cycle"]},
    {"name": "Goblin Barrel (Evo)", "elixir": 3, "hitpoints": 0, "damage": 0, "dps": 0, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Epic", "role": "win_condition", "archetypes": ["spell_bait"], "evo_available": True},
    {"name": "Miner (Evo)", "elixir": 3, "hitpoints": 1000, "damage": 144, "dps": 96, "range_val": 0, "speed": "Medium", "target": "Buildings", "rarity": "Legendary", "role": "win_condition", "archetypes": ["cycle", "control", "beatdown"], "evo_available": True},
]


def load_cards(api_key: str | None = None, use_static: bool = True) -> list[Card]:
    if use_static:
        return [Card(**c) for c in STATIC_CARD_DB]

    if api_key:
        try:
            return fetch_from_official_api(api_key)
        except Exception:
            pass

    try:
        return fetch_from_cr_api()
    except Exception:
        return [Card(**c) for c in STATIC_CARD_DB]


def build_card_text(card: Card) -> str:
    return (
        f"{card.name} is a {card.elixir}-elixir {card.rarity} {card.role}. "
        f"{'Can evolve. ' if card.evo_available else ''}"
        f"{card.speed} movement speed. "
        f"Targets {card.target}. "
        f"{card.hitpoints} hitpoints, {card.damage} damage, {card.dps} DPS. "
        f"{card.range_val} range. "
        f"Used in {', '.join(card.archetypes)} archetypes."
    )


if __name__ == "__main__":
    cards = load_cards()
    print(f"Loaded {len(cards)} cards")
    for c in cards[:5]:
        print(build_card_text(c))
