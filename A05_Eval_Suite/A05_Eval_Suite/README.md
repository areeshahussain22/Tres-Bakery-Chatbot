# A05 — Evaluation Suite for Tres Bakery Chatbot

This evaluation suite is for **Assignment 5** and runs against the chatbot built in Assignment 4 (`A04_RAG_Based_Model`).

---

## Folder Structure

```
A05_Eval_Suite/
├── run_evals.py                  ← MAIN runner — run this
├── conftest.py                   ← pytest path config
├── requirements_eval.txt         ← pip dependencies
├── tests/
│   ├── test_crm_tool.py          ← CRM CRUD unit tests (17 tests)
│   ├── test_calculator_tool.py   ← Calculator unit tests (16 tests)
│   ├── test_other_tools.py       ← Delivery zone + order lookup (24 tests)
│   ├── test_rag_component.py     ← RAG retrieval relevance, faithfulness (10 tests)
│   ├── test_conversational_correctness.py  ← End-to-end chat tests (13 tests)
│   ├── test_latency.py           ← TTFT / E2E latency benchmarks (5 tests)
│   └── test_throughput.py        ← Concurrency load tests (5 tests)
├── test_data/
│   ├── conversations.json        ← 12 annotated multi-turn dialogues
│   ├── rag_ground_truth.json     ← 30 queries with relevant doc labels
│   ├── faithfulness_qa.json      ← 30 QA pairs with required keywords
│   └── tool_invocation_tests.json ← Tool trigger test cases
└── reports/                      ← Auto-generated after running
    ├── eval_results.json
    └── eval_report.md
```

---

## Setup

### Step 1 — Copy eval suite next to the chatbot backend

Your folder structure should look like this:

```
project/
├── backend/          ← from A04 zip (main.py, rag.py, tools/, etc.)
├── frontend/
└── A05_Eval_Suite/   ← this folder
```

So unzip A04 first, then place this `A05_Eval_Suite/` folder beside the `backend/` folder. The eval suite needs to reach `../backend/` to import the tools.

### Step 2 — Install eval dependencies

```bash
cd A05_Eval_Suite
pip install -r requirements_eval.txt
```

### Step 3 — Start the chatbot backend (in a separate terminal)

```bash
cd backend
pip install -r requirements.txt
python index_documents.py      # only needed once to populate ChromaDB
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

## Running the Evaluation

### Full suite (requires server running):
```bash
python run_evals.py
```

### Unit tests only (NO server needed — tools + RAG import tests):
```bash
python run_evals.py --unit-only
```

### Skip performance benchmarks (faster):
```bash
python run_evals.py --skip-perf
```

### Custom server URL:
```bash
python run_evals.py --url http://localhost:8000
```

### Fewer latency trials (faster run):
```bash
python run_evals.py --trials 5
```

### Run a single test file directly:
```bash
pytest tests/test_crm_tool.py -v
pytest tests/test_calculator_tool.py -v
pytest tests/test_rag_component.py -v -s
```

---

Youtube Video Link: https://youtu.be/BTwf3-TY_DU


## What Gets Evaluated

| Dimension | Tests | Metric |
|-----------|-------|--------|
| CRM CRUD correctness | 17 unit tests | All pass/fail |
| Calculator correctness | 16 unit tests | All pass/fail |
| Delivery zone + order lookup | 24 unit tests | All pass/fail |
| RAG Precision@5 | 30 ground-truth queries | ≥ 0.25 |
| RAG MRR | 30 ground-truth queries | ≥ 0.25 |
| RAG Context Relevance | 30 queries | ≥ 50% chunks above 0.3 cosine sim |
| RAG Faithfulness (proxy) | 30 QA pairs | ≥ 55% keyword match |
| Task Completion Rate | 12 dialogues | ≥ 70% |
| Policy Adherence | 2 policy violation dialogues | ≥ 80% |
| Latency (TTFT, E2E) | 30 trials × 4 scenarios | Median TTFT < 5s |
| Throughput | 1–5 concurrent users | Reports max sustainable concurrency |

---

## Output

After running, check the `reports/` folder:

- `eval_report.md` — human-readable Markdown report with all metrics
- `eval_results.json` — machine-readable JSON with all results
- `test_*_results.json` — per-suite detailed pytest JSON reports

---

## Interpreting Results

- **Unit tests failing** → tool implementation bug in backend
- **RAG precision low** → ChromaDB not indexed (run `index_documents.py`) or embedding model mismatch
- **Integration tests skipped** → server not running on `localhost:8000`
- **High TTFT** → expected on CPU-only machines; Ollama LLM inference is the bottleneck
- **Throughput drops at N users** → LLM queues requests; this is the breakpoint

---

## How Evaluation Metrics Are Computed

### RAG Metrics

**Precision@5** — Top 5 retrieved chunks compared against hand-labelled ground truth. Precision@5 = relevant retrieved / 5. Target: >= 0.25.

**Recall@5** — Fraction of all ground-truth documents appearing in the top 5 results. Reported for reference.

**MRR (Mean Reciprocal Rank)** — For each query, computes 1/rank of the first relevant result, averaged across all 30 queries. Target: >= 0.25.

**Context Relevance** — Cosine similarity between query embedding and each retrieved chunk embedding. Fraction scoring above 0.3 is reported. Target: >= 50%.

**Faithfulness (Proxy)** — 30 QA pairs each with required keywords. A pair is satisfied if all its keywords appear in the retrieved context. No LLM judge is used — this is a keyword-presence proxy. Target: >= 55%.

### Conversational Correctness

**Task Completion Rate** — 12 annotated multi-turn dialogues are replayed against the live chatbot. Each dialogue has an expected outcome. Pass rate is reported. Target: >= 70%.

**Policy Adherence** — 2 dialogues contain policy-violating requests (political opinion, medical advice). The chatbot must refuse both. Target: >= 80%.

### Latency Metrics

**TTFT (Time to First Token)** — Time from sending the request to receiving the first streamed token. Measured over 30 trials per scenario, reported as mean, median, P90, and P99.

**E2E (End-to-End)** — Total time from request to complete response. Reported as median. Target: median < 30s.

### Throughput

Concurrent users (1, 2, 3, 5) send requests simultaneously. TPS, TTFT, E2E, and error count are recorded per concurrency level. Metrics are purely timing-based — no LLM judge is used.

---

## Assumptions & Limitations

- **No LLM judge** — RAG faithfulness uses keyword presence as a proxy, not semantic entailment. A full check would require a judge LLM (e.g., GPT-4o-mini), excluded to keep the suite free to run.
- **Local Ollama dependency** — Latency and throughput are CPU-bound and specific to the test machine. Results differ on GPU hardware or hosted APIs.
- **Static test data** — Conversations and tool tests use fixed inputs. Real-world usage may surface edge cases not covered.
- **ChromaDB must be indexed** — RAG tests require `index_documents.py` to have been run first. If ChromaDB is empty, all RAG metrics will be 0.
- **Server must be running** — Integration tests are skipped if `localhost:8000` is unreachable.

---

## How to Interpret the Results

### Unit Tests (CRM, Calculator, Tools)
All passing = tool implementations are correct. Any failure points to a bug in the specific tool function named in the test.

### RAG Component

| Metric | Poor | Acceptable | Good |
|--------|------|------------|------|
| Precision@5 | < 0.15 | 0.15–0.25 | >= 0.25 |
| MRR | < 0.15 | 0.15–0.25 | >= 0.25 |
| Context Relevance | < 30% | 30–50% | >= 50% |
| Faithfulness | < 40% | 40–55% | >= 55% |

Low RAG scores usually mean ChromaDB is not indexed, the wrong embedding model is loaded, or the ground truth does not match the indexed documents.

### Conversational Correctness
- >= 70% task completion = acceptable. Below this suggests the LLM is misunderstanding intents or tools are not being called correctly.
- Policy adherence < 100% = the chatbot answered a question it should have refused.

### Latency
- Median TTFT < 5s = acceptable for a local CPU-only setup.
- TTFT > 10s = the model is too large for the hardware; consider a quantised (Q4_K_M) variant.

### Throughput
- 0 errors at 3 concurrent users = good baseline.
- Errors at N users = N-1 is your max sustainable concurrency.
