# Clash Royale Deck Analyzer & Generator

A Python toolkit for Clash Royale card data, semantic search, and deck analysis. Features a static card database (110+ cards), hybrid retrieval (FAISS dense vectors + BM25 keyword fused via RRF), and a standalone FastAPI card info server.

## Architecture

```
├── backend/              Core library
│   ├── config.py         Environment config (API keys, Neo4j/Postgres URIs, scoring weights)
│   ├── retrieval/        Vector + keyword search (implemented)
│   ├── agent/            Agent nodes (scaffolded)
│   ├── api/              API routes (scaffolded)
│   ├── builder/          Deck builder logic (scaffolded)
│   └── graph/            Knowledge graph (scaffolded)
├── data/
│   ├── pipeline/         Card loading, static DB, API fetchers
│   └── embeddings/       FAISS indexing, sentence-transformers, description builders
├── card-info-fetcher/    Standalone FastAPI server for card data & player API
├── frontend/             React app (scaffolded)
├── infra/                Nginx & Terraform (scaffolded)
└── tests/                Pytest suite (8 hermetic tests)
```

### Retrieval Pipeline

All cards are indexed with two complementary strategies:

- **Dense vectors** — `all-MiniLM-L6-v2` → FAISS `IndexFlatIP` for semantic similarity
- **Keyword** — BM25Okapi (`rank-bm25`) for exact/term matching
- **Fusion** — Reciprocal Rank Fusion combines both result lists

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -e .
```

Requires Python >= 3.11. See `pyproject.toml` for core dependencies or `requirements.txt` for the card-info-fetcher server.

## Usage

### Data Pipeline

```python
from data.pipeline.card_loader import load_cards
from data.embeddings.build_index import build_index

cards = load_cards(use_static=True)
build_index(cards)
```

### Run the demo

```bash
python run.py
```

### Hybrid Search

```python
from backend.retrieval.hybrid import HybridRetriever
from backend.retrieval.vector_store import VectorStore

retriever = HybridRetriever(VectorStore())
results = retriever.search("cheap cycle card")
```

### Card Info Server

```bash
cd card-info-fetcher
../.venv/bin/python server.py
```

See `card-info-fetcher/README.md` for endpoints and usage.

## Cards

The static database (`data/pipeline/card_loader.py`) covers ~110 cards across 7 roles and 6 archetypes, including evolution flags. Cards can also be fetched live from the official Clash Royale API or cr-api.com.

## Implementation Status

| Component | Status |
|---|---|
| Card data & pipeline | Complete |
| FAISS embedding index | Complete |
| BM25 retrieval | Complete |
| Hybrid search (RRF) | Complete |
| Card info fetcher server | Complete |
| Tests | Complete (8 tests) |
| Agent, API, Builder, Graph | Scaffolded |
| Frontend, Infra | Scaffolded |

## Testing

```bash
pytest
```
