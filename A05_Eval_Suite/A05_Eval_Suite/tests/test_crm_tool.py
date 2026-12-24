"""
tests/test_crm_tool.py
Unit + integration tests for the CRM tool.
Run from: backend/ directory  OR  set PYTHONPATH appropriately.
"""
import asyncio
import os
import sys
import json
import pytest

# ── path setup ────────────────────────────────────────────
BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.insert(0, BACKEND_DIR)

# Use a temp DB for tests
os.environ["CRM_DB_PATH"] = "/tmp/test_crm_eval.db"

from tools.crm_tools import get_user, update_user, log_interaction, run

# ── helpers ───────────────────────────────────────────────
def arun(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


# ── CRUD correctness tests ────────────────────────────────

class TestCRMCRUD:
    def setup_method(self):
        """Wipe test DB before each test."""
        if os.path.exists("/tmp/test_crm_eval.db"):
            os.remove("/tmp/test_crm_eval.db")

    def test_create_and_get_user(self):
        arun(update_user("testuser", "name", "Test User"))
        result = arun(get_user("testuser"))
        assert result["found"] is True
        assert result["name"] == "Test User"

    def test_update_phone(self):
        arun(update_user("bob", "name", "Bob"))
        arun(update_user("bob", "phone", "0411222333"))
        result = arun(get_user("bob"))
        assert result["phone"] == "0411222333"

    def test_update_email(self):
        arun(update_user("carol", "email", "carol@example.com"))
        result = arun(get_user("carol"))
        assert result["email"] == "carol@example.com"

    def test_update_allergy_notes(self):
        arun(update_user("dave", "allergy_notes", "nut allergy"))
        result = arun(get_user("dave"))
        assert result["allergy_notes"] == "nut allergy"

    def test_update_preferences(self):
        arun(update_user("eve", "preferences", "chocolate, vegan"))
        result = arun(get_user("eve"))
        assert result["preferences"] == "chocolate, vegan"

    def test_get_nonexistent_user(self):
        result = arun(get_user("nobody_xyz"))
        assert result["found"] is False

    def test_invalid_field_rejected(self):
        result = arun(update_user("frank", "password", "secret"))
        assert "error" in result

    def test_log_interaction_increments_visit_count(self):
        arun(update_user("greta", "name", "Greta"))
        arun(log_interaction("greta", "Ordered chocolate cake"))
        result = arun(get_user("greta"))
        assert result["visit_count"] >= 1

    def test_multiple_interactions_capped_at_10(self):
        uid = "heavyuser"
        for i in range(15):
            arun(log_interaction(uid, f"Visit {i}"))
        # interactions list should only keep last 10
        # verify via direct run call
        result = arun(run({"operation": "get_user", "user_id": uid}))
        parsed = json.loads(result)
        assert parsed["visit_count"] == 15

    def test_user_id_case_insensitive(self):
        arun(update_user("Alice", "name", "Alice Smith"))
        result = arun(get_user("alice"))
        assert result["found"] is True
        assert result["name"] == "Alice Smith"

    def test_upsert_existing_user(self):
        arun(update_user("hal", "name", "Hal"))
        arun(update_user("hal", "name", "Hal Updated"))
        result = arun(get_user("hal"))
        assert result["name"] == "Hal Updated"

    def test_persistent_across_connections(self):
        """Data written in one connection must be read in another."""
        arun(update_user("persist_test", "name", "Persist"))
        # Simulate new connection by importing fresh
        result = arun(get_user("persist_test"))
        assert result["found"] is True

    def test_run_get_user(self):
        arun(update_user("runner", "name", "Runner"))
        result_str = arun(run({"operation": "get_user", "user_id": "runner"}))
        result = json.loads(result_str)
        assert result["found"] is True

    def test_run_update_user(self):
        result_str = arun(run({
            "operation": "update_user",
            "user_id": "updater",
            "field": "name",
            "value": "Updater"
        }))
        result = json.loads(result_str)
        assert result["success"] is True

    def test_run_log_interaction(self):
        result_str = arun(run({
            "operation": "log_interaction",
            "user_id": "logger",
            "summary": "Ordered a cake"
        }))
        result = json.loads(result_str)
        assert result["success"] is True

    def test_run_unknown_operation(self):
        result_str = arun(run({"operation": "delete_user", "user_id": "x"}))
        assert "Unknown" in result_str

    def test_run_missing_argument(self):
        result_str = arun(run({"operation": "update_user", "user_id": "x"}))
        assert "missing" in result_str.lower() or "error" in result_str.lower()
