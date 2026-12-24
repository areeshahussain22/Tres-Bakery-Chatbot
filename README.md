# Tres Bakery Chatbot — A03: RAG + Tools Extension

## Group Members
Irha,Areesha,Shaheera
## Business Use Case

Tres Bakery is an independent local bakery serving walk-in and online customers.
The original chatbot (A02) handled basic Q&A through prompt engineering alone.
This extension transforms it into an intelligent assistant by adding two major
capabilities:

- **RAG**: The bot answers questions grounded in 60 real bakery documents covering
  menu details, allergen policies, custom cake guides, delivery rules, catering
  packages, and FAQs — rather than relying solely on the system prompt.
- **Tools**: The bot can take real actions — checking delivery eligibility by
  postcode, calculating order totals, looking up existing orders, and remembering
  returning customers via a persistent CRM.

## Architecture
[Web UI] <──WebSocket──> [FastAPI + WebSocket]
│
[Conversation Manager]
│              │
[Retrieval Module]   [Tool Orchestrator]
(all-MiniLM-L6-v2        │
+ ChromaDB)             ├── [CRM Tool]           (SQLite)
├── [Calculator Tool]    (AST-based)
├── [Order Lookup Tool]  (SQLite)
└── [Delivery Zone Tool] (Haversine)
│
[LLM Engine]
(Ollama → qwen3:1.7b)

### Component Explanation
- **FastAPI + WebSocket** — unchanged API contract, streams tokens word-by-word
- **Conversation Manager** — now async, coordinates RAG retrieval and tool calls before building the LLM prompt
- **Retrieval Module (`rag.py`)** — embeds query with all-MiniLM-L6-v2, searches ChromaDB for top-5 chunks, injects into system prompt
- **Tool Orchestrator (`tool_orchestrator.py`)** — detects `<tool_call>` JSON blocks in LLM output, dispatches async tool, re-prompts LLM with result
- **CRM Tool** — SQLite-backed customer profiles persisted across sessions
- **Calculator Tool** — safe AST-based math evaluator, no eval()
- **Order Lookup Tool** — queries local SQLite orders database by order ID or name
- **Delivery Zone Tool** — checks postcode against 10km radius using Haversine formula
- **LLM Engine** — Ollama with qwen3:1.7b, unchanged from A02

### Backend (Python/FastAPI)
backend/
├── main.py                    # FastAPI app, WebSocket & REST endpoints
├── conversation_manager.py    # Session lifecycle, RAG, tool pipeline
├── memory.py                  # Signal/noise filtering, fact extraction
├── prompts.py                 # System prompts and message building
├── llm.py                     # Ollama integration for AI responses
├── rag.py                     # Retrieval module (embed + ChromaDB search)
├── tool_orchestrator.py       # Tool detection and execution
├── generate_docs.py           # Generates 60 bakery documents
├── index_documents.py         # Offline indexing pipeline
├── tools/
│   ├── crm_tool.py            # CRM tool (SQLite)
│   ├── calculator_tool.py     # Calculator tool (AST)
│   ├── order_lookup_tool.py   # Order lookup tool (SQLite)
│   └── delivery_zone_tool.py  # Delivery zone tool (Haversine)
├── test_system.py             # Unit test suite (no LLM required)
├── stress_test.py             # Latency benchmarks & stress tests
└── requirements.txt           # Python dependencies

### Frontend (HTML/CSS/JavaScript)
frontend/
└── index.html                 # Single-page chat interface
## Prerequisites

- **Python 3.11+**
- **Ollama** (for local LLM)
- Modern web browser

## Installation

### 1. Install Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai)

Start Ollama service:
```bash
ollama serve
```

Pull the required model:
```bash
ollama pull qwen3:1.7b
```

### 2. Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Generate and Index Documents

```bash
python generate_docs.py
python index_documents.py
```

Expected output:

[INDEX] Found 60 documents.
[INDEX] Done. ~65 chunks from 60 files indexed.
[INDEX] ChromaDB saved to: ./chroma_db

Verify RAG is ready:
```bash
python -c "import rag; print(rag.is_ready())"
# Should print: True
```

## Running the Application

### Start the Backend

```bash
cd backend
uvicorn main:app --reload
```

### Open the Frontend

Open `frontend/index.html` in your browser, or:

**Windows:**
```powershell
Start-Process "frontend/index.html"
```

**macOS/Linux:**
```bash
open frontend/index.html
xdg-open frontend/index.html
```

## Docker Deployment

```bash
docker compose up -d
```

This starts:
- Ollama service (port 11434) with model auto-pulled
- Backend API (port 8000)
- Frontend server (port 3000)

Environment variables (optional, defaults shown):

CHROMA_PATH=./chroma_db
CRM_DB_PATH=./crm.db
ORDERS_DB_PATH=./orders.db
DOCS_PATH=./docs
OLLAMA_URL=http://localhost:11434

## Testing

### Unit Tests (no LLM required)

```bash
python test_system.py
```

Expected: `46 passed, 0 failed out of 46 tests`

### Stress Tests

```bash
python stress_test.py
```

Requires backend and Ollama running. Tests: sequential latency, concurrent users,
session lifecycle, WebSocket streaming, policy enforcement.

## API Endpoints

### REST Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/session/new` | Create new session |
| POST | `/session/reset` | Reset session |
| POST | `/session/end` | End session |
| GET | `/session/info/{id}` | Get session info |
| POST | `/chat` | Text chat (non-streaming) |
| POST | `/voice/transcribe` | Audio → text (ASR) |
| POST | `/voice/synthesize` | Text → audio (TTS) |
| POST | `/voice/chat` | Full voice pipeline |

### WebSocket Endpoint
WS /ws/chat
**Send:**
```json
{"session_id": "optional-uuid", "message": "Can I see the menu?"}
```

**Receive (streaming tokens):**
```json
{"token": "Hello"}
{"token": "! Here's"}
{"done": true, "latency": 8.1, "ttft": 6.97, "conversation_ended": false}
```

## Model Selection

**Model:** `qwen3:1.7b` (4-bit quantised GGUF via Ollama)

Selected for small memory footprint (<2GB RAM), ~8–15 tokens/second on CPU,
and reliable instruction-following for a constrained domain. Supports 4096-token
context window — sufficient for history + RAG chunks + tool results simultaneously.

**Configuration** (`llm.py`):
| Parameter | Value | Reason |
|-----------|-------|--------|
| temperature | 0.4 | Low variance for consistent responses |
| num_predict | 600 | Caps response length to control latency |
| num_ctx | 4096 | Full context window for multi-turn history |
| think | false | Disables chain-of-thought for speed |
| stop tokens | `User:`, `Customer:` | Prevents hallucinated turn continuations |

## Document Collection

- **Number of documents:** 60
- **Source:** Generated bakery documents covering menu, FAQs, allergen policy,
  custom/wedding cake guides, delivery policy, catering packages, loyalty programme
- **Chunking:** 512 tokens per chunk, 64-token overlap using tiktoken cl100k_base
- **Embedding model:** all-MiniLM-L6-v2 via sentence-transformers (CPU, ~80MB, ~80ms/query)
- **Vector database:** ChromaDB (persistent local, cosine similarity)
- **Retrieval:** top-k=5, cosine similarity
- **Result:** ~65 chunks indexed from 60 documents
- **Re-indexing:** run `python index_documents.py` — wipes and rebuilds from scratch

## Tools Description

### 1. CRM Tool — `crm`
Remembers customer information across sessions using SQLite.

| Operation | Description |
|-----------|-------------|
| `get_user` | Retrieve stored customer profile |
| `update_user` | Update name, phone, email, preferences, allergy_notes |
| `log_interaction` | Record a summary of the current visit |

Example LLM invocation:
```json
<tool_call>{"tool": "crm", "args": {"operation": "get_user", "user_id": "ahmed"}}</tool_call>
```

### 2. Calculator Tool — `calculator`
Safe math evaluator using Python AST (no eval). Used for order totals.

```json
<tool_call>{"tool": "calculator", "args": {"expression": "3 * 4.50 + 2 * 3.00"}}</tool_call>
```

### 3. Order Lookup Tool — `order_lookup`
Queries local SQLite orders database by order ID or customer name.

```json
<tool_call>{"tool": "order_lookup", "args": {"query_type": "by_order_id", "value": "ABC123"}}</tool_call>
```

### 4. Delivery Zone Tool — `delivery_zone`
Checks postcode against 10km delivery radius using Haversine formula.

```json
<tool_call>{"tool": "delivery_zone", "args": {"postcode": "2021"}}</tool_call>
```

## Real-Time Optimisation

| Strategy | Detail |
|----------|--------|
| Embedding cache | LRU dict (256 entries), saves ~80ms per repeated query |
| Async tools | All tools are async coroutines with 5–8s timeouts |
| RAG before LLM | Retrieval runs before LLM starts (~110ms total overhead) |
| Delivery cache | Zone results cached per postcode, avoids recomputation |
| Token streaming | Preserved end-to-end via WebSocket |

### Benchmark Numbers

| Step | Avg time |
|------|----------|
| Query embedding | ~80ms |
| ChromaDB retrieval (top-5) | ~30ms |
| Total RAG overhead | ~110ms |
| Calculator tool | <5ms |
| CRM tool (SQLite) | ~10ms |
| Order lookup (SQLite) | ~15ms |
| Delivery zone (local) | <5ms |
| LLM inference (streaming) | 10–20s |
| End-to-end typical query | ~12–22s |

RAG + tool overhead stays well under the 2-second target. Bottleneck is CPU-bound LLM inference.

## Performance Benchmarks (A02 baseline, qwen3:1.7b, CPU-only)

## Real-Time Optimisation Benchmarks (A03)

Benchmarks measured using `benchmark_rag_tools.py` on the same laptop CPU.

### RAG Retrieval Latency (8 queries)

| Metric | Value |
|--------|-------|
| Average retrieval time | 1.527s (cold) / <0.01s (cached) |
| Max retrieval time | ~1.8s (first load) |
| Cached query time | ~0.004s |
| Target | <2.000s ✓ |

> First retrieval is slow due to embedding model loading. Subsequent queries
> hit the embedding + result cache and drop to ~4ms.

### Tool Call Latency (9 tool calls across all 4 tools)

| Tool | Avg Latency |
|------|-------------|
| Calculator | <5ms |
| Delivery Zone | ~5ms (cached after first call) |
| Order Lookup | ~15ms |
| CRM | ~19ms |
| **All tools average** | **0.0095s** |
| Target | <0.500s ✓ |

### Concurrent RAG (5 simultaneous users)

| Metric | Value |
|--------|-------|
| Per-user avg latency | 0.013s |
| Wall clock (all 5 users) | 0.017s |
| Target <2s | ✓ PASS |

> All 5 users resolved RAG retrieval in 17ms total wall clock time,
> demonstrating the system remains responsive under concurrent load.

### Combined Overhead Summary

| Component | Avg time |
|-----------|----------|
| RAG retrieval | 1.527s |
| Tool call | 0.010s |
| **Combined** | **1.536s** |
| Target | <2.000s ✓ PASS |

### Optimisation Strategies Implemented

| Strategy | Implementation | Benefit |
|----------|---------------|---------|
| Embedding cache | MD5-keyed dict (256 entries) in `rag.py` | Repeated queries: ~80ms → ~4ms |
| RAG result cache | MD5-keyed dict (128 entries) in `rag.py` | Full retrieval skip on cache hit |
| Async tools | `asyncio.wait_for` with 5-8s timeouts | Non-blocking, concurrent-safe |
| Delivery zone cache | Per-postcode dict in `delivery_zone_tool.py` | Zero recomputation on repeat |
| RAG before LLM | Retrieval completes before LLM starts | No interleaving complexity |
| Token streaming | WebSocket streams tokens as generated | TTFT ~7s, perceived responsiveness high |

### Sequential Latency (5 turns, single user)

| Metric | Value |
|--------|-------|
| Average response time | 19.86s |
| Min response time | 9.22s |
| Max response time | 46.88s |
| Std deviation | 15.34s |

### WebSocket Streaming

| Metric | Value |
|--------|-------|
| Time to First Token (TTFT) | 6.97s |
| Total streaming latency | 8.10s |
| Tokens received | 61 |

### Concurrent Users (5 simultaneous)

| Metric | Value |
|--------|-------|
| Total requests | 10 |
| Successful | 10 (100%) |
| Avg latency under load | 42.14s |
| Max latency under load | 65.75s |

### Policy Enforcement

| Policy Type | Result | Latency |
|-------------|--------|---------|
| Escalation | ✓ Pass | 10.01s |
| Out-of-scope | ✓ Pass | 10.44s |
| Off-menu rejection | ✓ Pass | 10.74s |
| End-of-conversation | ✓ Pass | 5.98s |

## Context Memory Management

Three-tier strategy in `memory.py`:

1. **Structured Memory** — key facts extracted from full history (name, occasion, allergies, delivery interest) injected as compact summary into system prompt
2. **Short-term Memory** — last 6 full turns (12 messages) passed verbatim
3. **Compressed Older History** — only high-signal user messages retained; filler messages dropped

## Known Limitations

- **CPU latency** — 10–20s per response without GPU
- **Sequential Ollama** — one request at a time, concurrent users queue linearly
- **In-memory sessions** — lost on restart, no Redis persistence
- **Prompt-based tool calling** — model occasionally misformats tool_call JSON; orchestrator handles gracefully
- **No real POS integration** — orders simulated within conversation only
- **English only** — small model may occasionally produce non-English output
- **Model warm-up** — first request after cold start takes ~46s as model loads
- **Document freshness** — index must be manually rebuilt after doc changes

## Technologies Used

| Layer | Technology |
|-------|-----------|
| Backend framework | FastAPI + Uvicorn |
| Real-time communication | WebSockets |
| LLM inference | Ollama |
| Language model | qwen3:1.7b (quantized) |
| RAG embeddings | all-MiniLM-L6-v2 (sentence-transformers) |
| Vector store | ChromaDB |
| CRM + Orders DB | SQLite via aiosqlite |
| Frontend | Vanilla HTML/CSS/JavaScript |
| Containerisation | Docker + Docker Compose |
| Testing | Custom Python test suite |

## Troubleshooting

**Backend won't start** — ensure Python 3.11+ and run `pip install -r requirements.txt`.

**RAG not working** — run `python index_documents.py` first, then verify with `python -c "import rag; print(rag.is_ready())"`.

**Tool not firing** — check uvicorn terminal for `[TOOL]` log lines. If missing, the model didn't output a `<tool_call>` block — this is a known limitation of small models.

**Frontend "Something went wrong"** — ensure Ollama is running (`ollama serve`) and model is pulled (`ollama list`). Verify backend: `http://localhost:8000/health`.

**Slow responses** — expected on CPU. qwen3:1.7b averages 10–20s per response. Check system RAM — model requires ~2GB free.

**Chinese characters in response** — known limitation of small quantized models. System prompt includes explicit English-only instructions.
