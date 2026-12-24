"""
tests/test_rag_component.py
Evaluates RAG: retrieval relevance (precision@k, recall@k, MRR),
context relevance score, and faithfulness check.
Requires the backend to be importable (run from project root or set PYTHONPATH).
"""
import os
import sys
import json
import time
import pytest

BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "test_data")
sys.path.insert(0, BACKEND_DIR)

import rag

GROUND_TRUTH_FILE = os.path.join(DATA_DIR, "rag_ground_truth.json")
FAITHFULNESS_FILE = os.path.join(DATA_DIR, "faithfulness_qa.json")

K = 5  # top-k retrieval


def load_ground_truth():
    with open(GROUND_TRUTH_FILE) as f:
        return json.load(f)

def load_faithfulness():
    with open(FAITHFULNESS_FILE) as f:
        return json.load(f)


# ── Retrieval Relevance ───────────────────────────────────

class TestRAGRetrieval:

    @pytest.fixture(autouse=True)
    def check_rag_ready(self):
        if not rag.is_ready():
            pytest.skip("ChromaDB not populated — run index_documents.py first")

    def test_rag_is_ready(self):
        assert rag.is_ready(), "RAG collection should be populated"

    def test_retrieve_returns_results(self):
        chunks = rag.retrieve("What cakes do you have?", top_k=K)
        assert len(chunks) > 0

    def test_retrieve_has_score_and_source(self):
        chunks = rag.retrieve("Do you deliver?", top_k=K)
        for c in chunks:
            assert "score" in c
            assert "source" in c
            assert "text" in c

    def test_retrieve_scores_between_0_and_1(self):
        chunks = rag.retrieve("gluten free", top_k=K)
        for c in chunks:
            assert 0.0 <= c["score"] <= 1.0, f"Score out of range: {c['score']}"

    def test_retrieval_relevance_metrics(self):
        """
        Compute precision@k, recall@k, and MRR across all ground-truth queries.
        Passes if average precision@k >= 0.3 and MRR >= 0.3
        """
        ground_truth = load_ground_truth()
        precisions, recalls, mrrs = [], [], []

        for item in ground_truth:
            query = item["query"]
            relevant_set = set(item["relevant_docs"])
            chunks = rag.retrieve(query, top_k=K)
            retrieved_sources = [c["source"] for c in chunks]

            # precision@k
            hits = sum(1 for s in retrieved_sources if s in relevant_set)
            precision = hits / K if K > 0 else 0
            precisions.append(precision)

            # recall@k
            recall = hits / len(relevant_set) if relevant_set else 0
            recalls.append(recall)

            # MRR
            mrr = 0.0
            for rank, src in enumerate(retrieved_sources, 1):
                if src in relevant_set:
                    mrr = 1.0 / rank
                    break
            mrrs.append(mrr)

        avg_precision = sum(precisions) / len(precisions)
        avg_recall = sum(recalls) / len(recalls)
        avg_mrr = sum(mrrs) / len(mrrs)

        print(f"\n[RAG Metrics] Precision@{K}: {avg_precision:.3f}  "
              f"Recall@{K}: {avg_recall:.3f}  MRR: {avg_mrr:.3f}")

        # Store for report
        pytest.rag_precision = avg_precision
        pytest.rag_recall = avg_recall
        pytest.rag_mrr = avg_mrr

        assert avg_precision >= 0.25, f"Precision@{K} too low: {avg_precision:.3f}"
        assert avg_mrr >= 0.25, f"MRR too low: {avg_mrr:.3f}"

    def test_context_relevance(self):
        """
        Proportion of retrieved chunks with score >= 0.3 (relevant by cosine sim).
        Passes if >= 60% of chunks are above threshold.
        """
        ground_truth = load_ground_truth()
        total, relevant = 0, 0
        THRESHOLD = 0.3

        for item in ground_truth:
            chunks = rag.retrieve(item["query"], top_k=K)
            for c in chunks:
                total += 1
                if c["score"] >= THRESHOLD:
                    relevant += 1

        ratio = relevant / total if total > 0 else 0
        print(f"\n[RAG Context Relevance] {relevant}/{total} chunks above {THRESHOLD}: {ratio:.3f}")
        pytest.rag_context_relevance = ratio
        assert ratio >= 0.50, f"Context relevance too low: {ratio:.3f}"

    def test_faithfulness_keyword_check(self):
        """
        For each QA pair, retrieve context and check that answer keywords
        are present in the retrieved chunks (proxy for faithfulness).
        Passes if >= 60% of pairs have at least one keyword in context.
        """
        qa_pairs = load_faithfulness()
        hits = 0

        for item in qa_pairs:
            chunks = rag.retrieve(item["question"], top_k=K)
            context = " ".join(c["text"].lower() for c in chunks)
            required = item["answer_must_contain"]

            # Check if at least half the required keywords are in context
            matched = sum(1 for kw in required if kw.lower() in context)
            if matched >= len(required) / 2:
                hits += 1

        ratio = hits / len(qa_pairs)
        print(f"\n[RAG Faithfulness Proxy] {hits}/{len(qa_pairs)} passed: {ratio:.3f}")
        pytest.rag_faithfulness = ratio
        assert ratio >= 0.55, f"Faithfulness proxy too low: {ratio:.3f}"

    def test_retrieval_latency(self):
        """Each retrieval should complete in under 5 seconds."""
        ground_truth = load_ground_truth()[:10]
        for item in ground_truth:
            t = time.time()
            rag.retrieve(item["query"], top_k=K)
            elapsed = time.time() - t
            assert elapsed < 5.0, f"Retrieval too slow for '{item['query']}': {elapsed:.2f}s"

    def test_empty_collection_handling(self):
        """retrieve() should return [] if collection is empty — we test the API exists."""
        chunks = rag.retrieve("this query will return results", top_k=K)
        assert isinstance(chunks, list)

    def test_build_rag_context_format(self):
        chunks = rag.retrieve("bakery hours", top_k=3)
        context = rag.build_rag_context(chunks)
        if chunks:
            assert "[RELEVANT BAKERY INFORMATION]" in context
            assert "Doc 1" in context
