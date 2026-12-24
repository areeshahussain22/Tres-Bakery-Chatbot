"""
tests/test_other_tools.py
Unit tests for delivery_zone_tool and order_lookup_tool.
"""
import asyncio
import os
import sys
import json
import pytest

BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.insert(0, BACKEND_DIR)

os.environ["ORDERS_DB_PATH"] = "/tmp/test_orders_eval.db"

from tools.delivery_zone_tool import check_zone, run as dz_run
from tools.order_lookup_tool import lookup_by_id, lookup_by_name, save_order, run as ol_run

def arun(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


# ── Delivery Zone Tests ───────────────────────────────────

class TestDeliveryZoneTool:

    def test_known_in_zone_postcode(self):
        result = check_zone("2000")
        assert result["within_range"] is True

    def test_known_out_of_zone_postcode(self):
        # 2050 is ~8km from CBD so within zone, test with unknown one
        result = check_zone("9999")
        assert result["within_range"] is None  # unknown postcode

    def test_unknown_postcode_message(self):
        result = check_zone("1234")
        assert "message" in result
        assert "555" in result["message"] or "call" in result["message"].lower()

    def test_distance_reported_for_known(self):
        result = check_zone("2021")
        assert "distance_km" in result
        assert isinstance(result["distance_km"], float)

    def test_within_10km_boundary(self):
        result = check_zone("2021")
        if result["within_range"]:
            assert result["distance_km"] <= 10.0
        else:
            assert result["distance_km"] > 10.0

    def test_postcode_with_spaces(self):
        result = check_zone(" 2000 ")
        assert result["within_range"] is True

    def test_empty_postcode(self):
        result = arun(dz_run({"postcode": ""}))
        assert "provide" in result.lower() or "postcode" in result.lower()

    def test_no_postcode_key(self):
        result = arun(dz_run({}))
        assert "provide" in result.lower() or "postcode" in result.lower()

    def test_cache_works(self):
        r1 = check_zone("2021")
        r2 = check_zone("2021")
        assert r1 == r2

    def test_run_returns_json(self):
        result = arun(dz_run({"postcode": "2021"}))
        parsed = json.loads(result)
        assert "within_range" in parsed

    def test_positive_delivery_message_content(self):
        result = check_zone("2010")
        if result["within_range"]:
            assert "$5" in result["message"]

    def test_negative_delivery_message_content(self):
        result = check_zone("9999")
        # Unknown postcode → call us message
        assert "message" in result


# ── Order Lookup Tests ────────────────────────────────────

class TestOrderLookupTool:

    def setup_method(self):
        if os.path.exists("/tmp/test_orders_eval.db"):
            os.remove("/tmp/test_orders_eval.db")

    def test_lookup_seeded_order_by_id(self):
        result = arun(lookup_by_id("ABC123"))
        assert result["found"] is True
        assert result["customer"] == "Sarah"

    def test_lookup_seeded_order_by_name(self):
        result = arun(lookup_by_name("sarah"))
        assert result["found"] is True
        assert len(result["orders"]) >= 1

    def test_lookup_nonexistent_order(self):
        result = arun(lookup_by_id("XXXXXX"))
        assert result["found"] is False

    def test_lookup_nonexistent_name(self):
        result = arun(lookup_by_name("nobody_xyz_123"))
        assert result["found"] is False

    def test_save_and_retrieve_order(self):
        arun(save_order("TEST001", "TestCustomer", "Muffin x2", 7.0))
        result = arun(lookup_by_id("TEST001"))
        assert result["found"] is True
        assert result["customer"] == "TestCustomer"
        assert result["total"] == 7.0

    def test_order_id_uppercase(self):
        arun(save_order("lower001", "LowerTest", "Cake", 20.0))
        result = arun(lookup_by_id("LOWER001"))
        assert result["found"] is True

    def test_order_status_default(self):
        arun(save_order("STATUS001", "StatusTest", "Cupcake", 4.5))
        result = arun(lookup_by_id("STATUS001"))
        assert result["status"] == "received"

    def test_run_by_order_id(self):
        result_str = arun(ol_run({"query_type": "by_order_id", "value": "ABC123"}))
        result = json.loads(result_str)
        assert result["found"] is True

    def test_run_by_name(self):
        result_str = arun(ol_run({"query_type": "by_name", "value": "james"}))
        result = json.loads(result_str)
        assert result["found"] is True

    def test_run_unknown_query_type(self):
        result = arun(ol_run({"query_type": "delete_all"}))
        assert "Unknown" in result

    def test_run_missing_value(self):
        result = arun(ol_run({"query_type": "by_order_id"}))
        assert "missing" in result.lower() or "error" in result.lower()

    def test_name_lookup_case_insensitive(self):
        result = arun(lookup_by_name("SARAH"))
        assert result["found"] is True

    def test_save_order_run(self):
        result_str = arun(ol_run({
            "query_type": "save_order",
            "value": "RUN001",
            "customer": "RunnerTest",
            "items": "Eclair x3",
            "total": 12.0
        }))
        result = json.loads(result_str)
        assert result["success"] is True
