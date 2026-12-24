# index_documents.py — Offline indexing pipeline
# Usage: python index_documents.py
# Re-runnable: existing chunks are replaced on re-run.

import os
import time
import hashlib
from pathlib import Path
from sentence_transformers import SentenceTransformer
import chromadb
import tiktoken

# ─── Config ───────────────────────────────────────────────
DOCS_PATH    = os.getenv("DOCS_PATH",   "./docs")
CHROMA_PATH  = os.getenv("CHROMA_PATH", "./chroma_db")
COLLECTION   = "tres_bakery_docs"
EMBED_MODEL  = "all-MiniLM-L6-v2"
CHUNK_TOKENS = 512
OVERLAP_TOKENS = 64

# ─── Token-aware chunker ──────────────────────────────────
enc = tiktoken.get_encoding("cl100k_base")

def chunk_text(text: str, source: str) -> list[dict]:
    """Split text into overlapping token-based chunks."""
    tokens  = enc.encode(text)
    chunks  = []
    start   = 0
    step    = CHUNK_TOKENS - OVERLAP_TOKENS

    while start < len(tokens):
        end      = min(start + CHUNK_TOKENS, len(tokens))
        chunk_t  = tokens[start:end]
        chunk_s  = enc.decode(chunk_t)
        chunk_id = hashlib.md5(f"{source}:{start}".encode()).hexdigest()

        chunks.append({
            "id":   chunk_id,
            "text": chunk_s,
            "meta": {"source": source, "start_token": start}
        })
        if end == len(tokens):
            break
        start += step

    return chunks

# ─── Document readers ─────────────────────────────────────

def read_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def read_md(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    except Exception as e:
        print(f"  [WARN] Could not read PDF {path.name}: {e}")
        return ""

READERS = {
    ".txt": read_txt,
    ".md":  read_md,
    ".pdf": read_pdf,
}

# ─── Main pipeline ────────────────────────────────────────

def run():
    docs_dir = Path(DOCS_PATH)
    if not docs_dir.exists():
        print(f"[INDEX] Creating docs folder at {DOCS_PATH}")
        docs_dir.mkdir(parents=True)
        print("[INDEX] Put your .txt / .md / .pdf files in the docs/ folder and re-run.")
        return

    # Collect all supported files
    files = [
        f for f in docs_dir.rglob("*")
        if f.suffix.lower() in READERS and f.is_file()
    ]

    if not files:
        print(f"[INDEX] No documents found in {DOCS_PATH}. Add .txt/.md/.pdf files.")
        return

    print(f"[INDEX] Found {len(files)} documents.")

    # Load embedder
    print("[INDEX] Loading embedding model...")
    embedder = SentenceTransformer(EMBED_MODEL)

    # Connect to ChromaDB — wipe collection for clean re-index
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        client.delete_collection(COLLECTION)
        print("[INDEX] Existing collection deleted (re-indexing from scratch).")
    except Exception:
        pass
    collection = client.create_collection(
        name=COLLECTION,
        metadata={"heuristic": "cosine"}
    )

    total_chunks = 0
    t_start = time.time()

    for file in files:
        suffix = file.suffix.lower()
        reader = READERS[suffix]
        text   = reader(file)

        if not text.strip():
            print(f"  [SKIP] {file.name} — empty after reading")
            continue

        chunks = chunk_text(text, source=file.name)
        if not chunks:
            continue

        # Batch embed
        texts = [c["text"] for c in chunks]
        vecs  = embedder.encode(texts, normalize_embeddings=True, show_progress_bar=False)

        collection.upsert(
            ids        = [c["id"]  for c in chunks],
            documents  = [c["text"] for c in chunks],
            embeddings = [v.tolist() for v in vecs],
            metadatas  = [c["meta"] for c in chunks],
        )

        total_chunks += len(chunks)
        print(f"  ✓ {file.name} — {len(chunks)} chunks")

    elapsed = round(time.time() - t_start, 2)
    print(f"\n[INDEX] Done. {total_chunks} chunks from {len(files)} files indexed in {elapsed}s.")
    print(f"[INDEX] ChromaDB saved to: {CHROMA_PATH}")


if __name__ == "__main__":
    run()