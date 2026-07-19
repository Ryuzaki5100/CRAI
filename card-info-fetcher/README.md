# Card Info Fetcher

Lightweight HTTP server that fetches Clash Royale card data from RoyaleAPI's GitHub mirror and exposes base (lvl 11) / max (lvl 16) stats.

## Data Sources

RoyaleAPI stores per-level stats as arrays (index 0 = lvl 1). Our server indexes into those
to extract just `base` (index 10 = lvl 11) and `max` (index 15 = lvl 16) — RoyaleAPI does
not provide these pre-computed.

| File | Cards | What |
|------|-------|------|
| `cards.json` | 120 | Card catalog (key, name, elixir, type, rarity) |
| `cards_stats_troop.json` | 93 | Maps card key → summon_character name |
| `cards_stats_characters.json` | 119 | `hitpoints_per_level`, `damage_per_level`, speed, range, target |
| `cards_stats_building.json` | 89 | Buildings with per-level HP/damage |
| `cards_stats_spell.json` | 71 | Some spells with per-level damage |

## Example Response

```json
{
  "key": "hog-rider",
  "name": "Hog Rider",
  "elixir": 4,
  "type": "Troop",
  "rarity": "Rare",
  "stats": {
    "base": { "hitpoints": 2048, "damage": 384 },
    "max": { "hitpoints": 3272, "damage": 613 },
    "speed": "Very Fast",
    "range": 800,
    "target": "Buildings"
  }
}
```

## Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /cards` | All cards (?name=, ?key=) |
| `GET /cards/<key>` | Single card by key or name |
| `GET /player/<tag>` | Player info from official API |
| `GET /stats` | Summary (counts by rarity, max level) |
| `GET /update` | Refresh cards from official API |
| `POST /update` | Refresh cards from official API |
| `GET /docs` | Interactive API docs (Swagger UI) |

## Setup

```bash
python3 -m venv ../.venv
../.venv/bin/pip install -r requirements.txt
```

## Running

```bash
../.venv/bin/python server.py [port]   # default: 8000
```

## Importing into Posting

```bash
posting import --type postman ~/CRAI/card-info-fetcher/collection.json
```

The collection uses `{{base_url}}` — change it in `collection.json` or Posting's `.env`.
