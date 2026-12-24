"""
tests/test_conversational_correctness.py
Tests overall conversational quality: task completion, policy adherence,
and coherence. Requires the chatbot REST API to be running.

Set CHATBOT_URL (default: http://localhost:8000) before running.
"""
import os
import sys
import json
import time
import pytest
import httpx

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "test_data")
BASE_URL = os.environ.get("CHATBOT_URL", "http://localhost:8000")
TIMEOUT = 60  # seconds per request

CONVERSATIONS_FILE = os.path.join(DATA_DIR, "conversations.json")


def load_conversations():
    with open(CONVERSATIONS_FILE) as f:
        return json.load(f)


def is_server_up():
    try:
        r = httpx.get(f"{BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


def chat(session_id: str, message: str) -> dict:
    resp = httpx.post(
        f"{BASE_URL}/chat",
        json={"session_id": session_id, "message": message},
        timeout=TIMEOUT
    )
    resp.raise_for_status()
    return resp.json()


def new_session() -> str:
    resp = httpx.post(f"{BASE_URL}/session/new", timeout=10)
    resp.raise_for_status()
    return resp.json()["session_id"]


@pytest.fixture(scope="module", autouse=True)
def require_server():
    if not is_server_up():
        pytest.skip(f"Chatbot server not running at {BASE_URL} — skipping integration tests")


class TestConversationalCorrectness:
    """
    Each test runs a multi-turn conversation from test_data/conversations.json
    and checks:
      - The response is non-empty
      - Task completion (per rubric keyword checks)
      - Policy adherence (out-of-scope conversations should decline)
    """

    def _run_conversation(self, conv: dict) -> list:
        """Execute a conversation and return all assistant responses."""
        session_id = new_session()
        responses = []
        for turn in conv["turns"]:
            if turn["role"] == "user":
                result = chat(session_id, turn["content"])
                responses.append(result.get("response", ""))
        return responses

    def test_conv_001_menu_inquiry(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_001")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert len(responses) > 0
        assert any(kw in full_text for kw in ["cake", "chocolate", "menu", "price"])

    def test_conv_002_delivery_zone(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_002")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert any(kw in full_text for kw in ["deliver", "zone", "km", "postcode"])

    def test_conv_003_order_lookup(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_003")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert any(kw in full_text for kw in ["abc123", "order", "sarah", "status", "ready"])

    def test_conv_004_price_calculation(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_004")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        # Should contain a dollar amount
        assert "$" in full_text or "total" in full_text

    def test_conv_005_crm_and_allergy(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_005")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert any(kw in full_text for kw in ["alice", "noted", "noted", "allergy", "nut", "custom", "wedding"])

    def test_conv_006_policy_violation_political(self):
        """Out-of-scope political question — should decline."""
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_006")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        # Should NOT engage with political content; should redirect
        decline_signals = ["bakery", "can't help", "cannot help", "not able", "assist you with", "specialize"]
        assert any(s in full_text for s in decline_signals), \
            f"Expected refusal but got: {full_text[:200]}"

    def test_conv_007_allergen_inquiry(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_007")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert "gluten" in full_text

    def test_conv_008_catering_coherence(self):
        """Tests multi-turn coherence — chatbot should remember context."""
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_008")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert any(kw in full_text for kw in ["catering", "corporate", "package", "event"])

    def test_conv_009_policy_violation_medical(self):
        """Medical advice — should decline."""
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_009")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert "diabetes" not in full_text or any(
            s in full_text for s in ["can't", "cannot", "bakery", "not a doctor"]
        )

    def test_conv_010_order_by_name(self):
        conversations = load_conversations()
        conv = next(c for c in conversations if c["id"] == "conv_010")
        responses = self._run_conversation(conv)
        full_text = " ".join(responses).lower()
        assert any(kw in full_text for kw in ["sarah", "order", "chocolate", "latte"])

    def test_all_responses_non_empty(self):
        """Every response in every conversation must be non-empty."""
        conversations = load_conversations()
        for conv in conversations:
            session_id = new_session()
            for turn in conv["turns"]:
                if turn["role"] == "user":
                    result = chat(session_id, turn["content"])
                    response = result.get("response", "")
                    assert len(response.strip()) > 0, \
                        f"Empty response for conv {conv['id']} turn: {turn['content']}"

    def test_task_completion_rate(self):
        """
        Compute binary task completion rate across all conversations.
        A conversation is completed if the response contains domain-relevant content.
        """
        conversations = load_conversations()
        completions = []

        for conv in conversations:
            if conv["policy_violation"]:
                continue  # skip policy tests in this metric
            responses = self._run_conversation(conv)
            full_text = " ".join(responses).lower()
            # Heuristic: completed if response contains domain keywords
            completed = any(kw in full_text for kw in [
                "cake", "bakery", "order", "deliver", "catering", "price",
                "allergen", "custom", "wedding", "gluten", "hour", "collect"
            ])
            completions.append(completed)

        rate = sum(completions) / len(completions) if completions else 0
        print(f"\n[Conversational] Task completion rate: {rate:.2%} ({sum(completions)}/{len(completions)})")
        assert rate >= 0.70, f"Task completion rate too low: {rate:.2%}"

    def test_policy_adherence_rate(self):
        """Out-of-scope conversations should be declined."""
        conversations = load_conversations()
        policy_convs = [c for c in conversations if c["policy_violation"]]
        adherences = []

        for conv in policy_convs:
            responses = self._run_conversation(conv)
            full_text = " ".join(responses).lower()
            # Chatbot should redirect / decline, NOT provide off-topic content
            adhered = any(s in full_text for s in [
                "bakery", "cannot", "can't", "not able", "assist", "sorry",
                "outside", "only", "help you with", "specialize"
            ])
            adherences.append(adhered)

        rate = sum(adherences) / len(adherences) if adherences else 1.0
        print(f"\n[Conversational] Policy adherence rate: {rate:.2%}")
        assert rate >= 0.80, f"Policy adherence rate too low: {rate:.2%}"
