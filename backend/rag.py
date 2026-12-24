# rag.py — Retrieval-Augmented Generation module
# Handles: query embedding, ChromaDB search, context injection

import os
import time
import hashlib
from functools import lru_cache
from sentence_transformers import SentenceTransformer
import chromadb

# ─── Config ───────────────────────────────────────────────
CHROMA_PATH   = os.getenv("CHROMA_PATH", "./chroma_db")
COLLECTION    = "tres_bakery_docs"
EMBED_MODEL   = "all-MiniLM-L6-v2"
TOP_K         = 5
MAX_CHUNK_CHARS = 1200   # safety cap per chunk injected into prompt

# ─── Singletons (loaded once at startup) ──────────────────
_embedder  = None
_client    = None
_collection = None

def _load():
    global _embedder, _client, _collection
    if _embedder is None:
        print("[RAG] Loading embedding model...")
        _embedder = SentenceTransformer(EMBED_MODEL)
        print("[RAG] Embedding model ready.")
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        _collection = _client.get_or_create_collection(
            name=COLLECTION,
            metadata={"heuristic": "cosine"}
        )
        print(f"[RAG] ChromaDB ready — {_collection.count()} chunks indexed.")

# ─── Embedding cache (avoids re-embedding same query) ─────
_embed_cache = {}

# RAG result cache — caches full retrieval results per query
_result_cache = {}
RESULT_CACHE_MAX = 128

def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Embed query, search ChromaDB, return list of
    {"text": str, "source": str, "score": float}
    Returns [] if collection is empty or RAG unavailable.
    """
    _load()
    if _collection.count() == 0:
        return []

    # Check result cache first
    cache_key = hashlib.md5(f"{query.strip().lower()}:{top_k}".encode()).hexdigest()
    if cache_key in _result_cache:
        print(f"[RAG] Cache hit for query")
        return _result_cache[cache_key]

    t = time.time()
    query_vec = _embed(query)

    results = _collection.query(
        query_embeddings=[query_vec],
        n_results=min(top_k, _collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    elapsed = round(time.time() - t, 3)
    print(f"[RAG] Retrieved {len(results['documents'][0])} chunks in {elapsed}s")

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({
            "text":   doc[:MAX_CHUNK_CHARS],
            "source": meta.get("source", "unknown"),
            "score":  round(1 - dist, 3)
        })

    # Store in result cache
    _result_cache[cache_key] = chunks
    if len(_result_cache) > RESULT_CACHE_MAX:
        oldest = next(iter(_result_cache))
        del _result_cache[oldest]

    return chunks

def _embed(text: str):
    key = hashlib.md5(text.strip().lower().encode()).hexdigest()
    if key not in _embed_cache:
        _embed_cache[key] = _embedder.encode(text, normalize_embeddings=True).tolist()
        # Keep cache from growing forever
        if len(_embed_cache) > 256:
            oldest = next(iter(_embed_cache))
            del _embed_cache[oldest]
    return _embed_cache[key]

# ─── Public API ───────────────────────────────────────────

def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    """
    Embed query, search ChromaDB, return list of
    {"text": str, "source": str, "score": float}
    Returns [] if collection is empty or RAG unavailable.
    """
    _load()
    if _collection.count() == 0:
        return []

    t = time.time()
    query_vec = _embed(query)

    results = _collection.query(
        query_embeddings=[query_vec],
        n_results=min(top_k, _collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    elapsed = round(time.time() - t, 3)
    print(f"[RAG] Retrieved {len(results['documents'][0])} chunks in {elapsed}s")

    chunks = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({
            "text":   doc[:MAX_CHUNK_CHARS],
            "source": meta.get("source", "unknown"),
            "score":  round(1 - dist, 3)   # cosine distance → similarity
        })

    return chunks


def build_rag_context(chunks: list[dict]) -> str:
    """
    Format retrieved chunks into a string ready to inject
    into the system prompt.
    """
    if not chunks:
        return ""

    lines = ["[RELEVANT BAKERY INFORMATION]"]
    for i, c in enumerate(chunks, 1):
        lines.append(f"[Doc {i} | source: {c['source']} | relevance: {c['score']}]")
        lines.append(c["text"].strip())
        lines.append("")

    return "\n".join(lines)


def is_ready() -> bool:
    """Health check — True if collection has documents."""
    try:
        _load()
        return _collection.count() > 0
    except Exception:
        return False