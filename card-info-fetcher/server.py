import json
import os
import sys
import urllib.error
import urllib.request
from typing import Optional

import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

CR_API_KEY = os.environ.get("CR_API_KEY", "")
OFFICIAL_FILE = os.path.join(os.path.dirname(__file__), "official_api_cards.json")


def load_cards():
    with open(OFFICIAL_FILE) as f:
        data = json.load(f)
    result = []
    for card in data.get("items", []) + data.get("supportItems", []):
        name = card["name"]
        key = name.lower().replace(" ", "-").replace(".", "").replace(",", "").replace("'", "")
        entry = {
            "key": key,
            "id": card["id"],
            "name": name,
            "elixir": card.get("elixirCost", 0),
            "max_level": card.get("maxLevel", 0),
            "rarity": card.get("rarity", "").capitalize(),
            "icon_urls": card.get("iconUrls", {}),
        }
        if card.get("maxEvolutionLevel"):
            entry["max_evolution_level"] = card["maxEvolutionLevel"]
        result.append(entry)
    return result


def update_official_json():
    if not CR_API_KEY:
        return {"error": "CR_API_KEY not set"}, 400
    try:
        headers = {"Authorization": f"Bearer {CR_API_KEY}", "Accept": "application/json"}
        req = urllib.request.Request("https://api.clashroyale.com/v1/cards", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            resp = json.loads(r.read().decode())
        with open(OFFICIAL_FILE, "w") as f:
            json.dump(resp, f, indent=2)
        n = len(resp.get("items", []))
        s = len(resp.get("supportItems", []))
        return {"message": f"OK — {n} cards + {s} support items"}, 200
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        return {"error": f"API {e.code}: {body}"}, e.code
    except Exception as e:
        return {"error": str(e)}, 500


CARDS = load_cards()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global CARDS
    CARDS = load_cards()
    yield


app = FastAPI(title="Card Info Fetcher", lifespan=lifespan)


@app.get("/")
@app.get("/cards")
def list_cards(name: str = Query(None), key: str = Query(None)):
    data = CARDS
    if name:
        data = [c for c in data if name.lower() in c["name"].lower()]
    if key:
        data = [c for c in data if key.lower() == c["key"]]
    return {"count": len(data), "cards": data}


@app.get("/cards/{card_key}")
def get_card(card_key: str):
    q = card_key.lower()
    data = [c for c in CARDS if c["key"] == q] or [c for c in CARDS if c["name"].lower() == q]
    if not data:
        raise HTTPException(status_code=404, detail=f"Card '{card_key}' not found")
    return data[0]


@app.get("/stats")
def stats():
    rarities = {}
    for c in CARDS:
        rarities[c["rarity"]] = rarities.get(c["rarity"], 0) + 1
    levels = {}
    for c in CARDS:
        l = c["max_level"]
        levels[str(l)] = levels.get(str(l), 0) + 1
    return {
        "total": len(CARDS),
        "by_rarity": rarities,
        "by_max_level": levels,
    }


@app.get("/update")
@app.post("/update")
def update():
    result, code = update_official_json()
    if code == 200:
        global CARDS
        CARDS = load_cards()
        result["reloaded"] = len(CARDS)
    return JSONResponse(content=result, status_code=code)


@app.get("/player")
def player_query(tag: str = Query(None)):
    return _fetch_player(tag)


@app.get("/player/{tag}")
def player_path(tag: str):
    return _fetch_player(tag)


def _fetch_player(tag: Optional[str]):
    if not CR_API_KEY:
        raise HTTPException(status_code=503, detail="CR_API_KEY not set")
    if not tag:
        raise HTTPException(status_code=400, detail="Player tag required")
    tag = tag.lstrip("#")
    try:
        headers = {"Authorization": f"Bearer {CR_API_KEY}", "Accept": "application/json"}
        req = urllib.request.Request(f"https://api.clashroyale.com/v1/players/%23{tag}", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            player = json.loads(r.read().decode())
        return player
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        raise HTTPException(status_code=e.code, detail=body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"\nCard Info Fetcher — {len(CARDS)} cards loaded")
    print(f"http://localhost:{port}")
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
