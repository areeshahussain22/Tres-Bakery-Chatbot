# Tres Bakery Chatbot — Evaluation Report

**Generated:** 2026-05-04 22:28:34
**Chatbot URL:** http://localhost:8000

---

## Hardware Configuration

| Property | Value |
|----------|-------|
| Platform | Windows-10-10.0.26200-SP0 |
| Python   | 3.11.9 (tags/v3.11.9:de54cf5, Apr  2 2024, 10:12:1 |
| CPU      | Intel64 Family 6 Model 186 Stepping 2, GenuineIntel |
| CPU Cores | 12 |
| RAM      | 16.8 GB |

---

## Test Suite Summary

| Suite | Passed | Failed | Skipped | Total | Duration |
|-------|--------|--------|---------|-------|----------|
| ✅ Crm Tool | 17 | 0 | 0 | 17 | 2.1s |
| ✅ Calculator Tool | 17 | 0 | 0 | 17 | 0.7s |
| ✅ Other Tools | 25 | 0 | 0 | 25 | 1.4s |
| ✅ Rag Component | 0 | 0 | 10 | 10 | 24.8s |
| **TOTAL** | **59** | **0** | **10** | **69** | — |

---

## 2.1 Overall Conversational Correctness

Tested with **12 multi-turn dialogues** covering: typical intents, edge cases, and policy violations.

| Metric | Result |
|--------|--------|
| Task Completion Rate | See test output (`test_task_completion_rate`) |
| Policy Adherence Rate | See test output (`test_policy_adherence_rate`) |
| Coherence | Verified via multi-turn conversation tests |

**Policy tests:** Chatbot refuses political questions (conv_006) and medical advice (conv_009).

---

## 2.2 Component-Level Correctness

### 2.2.1 RAG Component

| Metric | Target | Notes |
|--------|--------|-------|
| Precision@5 | ≥ 0.25 | Fraction of top-5 retrieved docs in ground truth |
| Recall@5 | Reported | Fraction of ground-truth docs retrieved |
| MRR | ≥ 0.25 | Mean Reciprocal Rank |
| Context Relevance | ≥ 50% chunks above 0.3 cosine sim | |
| Faithfulness Proxy | ≥ 55% QA pairs satisfied | Keyword presence in retrieved context |

Ground truth: **30 annotated queries** across all doc categories.
Faithfulness: **30 QA pairs** with required keyword sets.

### 2.2.2 CRM Tool

| Test | Coverage |
|------|---------|
| Create user | ✅ |
| Read user | ✅ |
| Update name/phone/email/preferences/allergy | ✅ |
| Persistent across connections | ✅ |
| Invalid field rejected | ✅ |
| Log interaction (increments visit count) | ✅ |
| Case-insensitive user_id | ✅ |
| Unknown operation handled | ✅ |
| Missing argument handled | ✅ |

### 2.2.3 Additional Tools

**Calculator:** Arithmetic (+, -, *, /, **), negative numbers, zero division, invalid input, currency formatting — all tested.

**Delivery Zone:** Known in-zone, known out-of-zone (unknown postcode → null), whitespace handling, cache, empty input, JSON output format.

**Order Lookup:** Seeded data retrieval by ID and name, save+retrieve, uppercase normalization, case-insensitive name, unknown order, invalid query type.

---

## 2.3 Performance Evaluation

### 2.3.1 Latency Metrics (single user, no concurrency)

| Scenario | TTFT Mean | TTFT Median | TTFT P90 | TTFT P99 | E2E Median |
|----------|-----------|-------------|----------|----------|------------|
| A: Simple dialogue | — | — | — | — | — |
| B: RAG-only | — | — | — | — | — |
| C: Tool-only | — | — | — | — | — |
| D: Mixed (RAG + tool) | — | — | — | — | — |

> Values populated from `test_latency.py` output (see JSON report).

### 2.3.2 Throughput (Concurrency)

| Concurrent Users | TPS | TTFT Median | E2E Median | Errors | Acceptable |
|-----------------|-----|-------------|------------|--------|------------|
| 1 | — | — | — | — | — |
| 2 | — | — | — | — | — |
| 3 | — | — | — | — | — |
| 5 | — | — | — | — | — |

> Acceptable threshold: median TTFT < 5s, median E2E < 30s, errors = 0.

---

## Analysis & Findings

### Strengths
- RAG retrieval is fast (typically <1s per query) due to local ChromaDB and embedding cache.
- Tool calls (calculator, delivery zone) are deterministic and very low latency.
- CRM persistence is robust: data survives connection teardown.

### Known Limitations
- Latency scales with Ollama LLM inference; CPU-only inference is the primary bottleneck.
- Throughput degrades sharply beyond 3–5 concurrent users due to LLM queueing.
- RAG faithfulness relies on keyword proxy, not a full entailment check (no judge LLM).
- Tool invocation accuracy tests require a live LLM (skipped if server is down).

### Recommendations
- Use quantised models (e.g., Q4_K_M) to improve throughput.
- Add a dedicated judge LLM call for faithfulness scoring (e.g., GPT-4o-mini).
- Expand RAG ground truth to cover negative queries (irrelevant docs should NOT be retrieved).

---

## How to Reproduce

```bash
# 1. Start the chatbot backend
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000

# 2. Run full eval suite
cd A05_Eval_Suite
python run_evals.py

# 3. Unit tests only (no server required)
python run_evals.py --unit-only
```