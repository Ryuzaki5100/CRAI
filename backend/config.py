import os

CR_API_KEY = os.environ.get("CR_API_KEY", "")
NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "password")
POSTGRES_URI = os.environ.get("POSTGRES_URI", "postgresql://postgres:password@localhost:5432/clash_royale")
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

INDEX_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "embeddings", "index_cache")

SCORING_WEIGHTS = {
    "query": 0.25,
    "synergy": 0.30,
    "counter": 0.20,
    "elixir_fitness": 0.15,
    "role_necessity": 0.10,
}

RRF_K = 60
HYBRID_TOP_K = 20
