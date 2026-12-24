"""
tests/test_calculator_tool.py
Unit tests for the calculator tool.
"""
import asyncio
import os
import sys
import pytest

BACKEND_DIR = os.path.join(os.path.dirname(__file__), "..", "backend")
sys.path.insert(0, BACKEND_DIR)

from tools.calculator_tool import calculate, run

def arun(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


class TestCalculatorTool:

    # ── Functional correctness ────────────────────────────

    def test_simple_addition(self):
        result = calculate("2 + 3")
        assert "5" in result

    def test_simple_multiplication(self):
        result = calculate("3 * 28")
        assert "84" in result

    def test_float_multiplication(self):
        result = calculate("3 * 4.50")
        assert "13.50" in result

    def test_compound_expression(self):
        result = calculate("3 * 28 + 2 * 6.50")
        # 84 + 13 = 97
        assert "97" in result

    def test_division(self):
        result = calculate("100 / 4")
        assert "25" in result

    def test_subtraction(self):
        result = calculate("50 - 12.50")
        assert "37.50" in result

    def test_power(self):
        result = calculate("2 ** 10")
        assert "1024" in result

    def test_negative_unary(self):
        result = calculate("-5 + 10")
        assert "5" in result

    def test_zero_division(self):
        result = calculate("10 / 0")
        assert "zero" in result.lower() or "error" in result.lower()

    def test_empty_expression(self):
        result = arun(run({"expression": ""}))
        assert "error" in result.lower() or "no expression" in result.lower()

    def test_invalid_expression(self):
        result = calculate("import os")
        assert "error" in result.lower()

    def test_string_in_expression(self):
        result = calculate("'hello' + 'world'")
        assert "error" in result.lower()

    def test_no_expression_key(self):
        result = arun(run({}))
        assert "error" in result.lower() or "no expression" in result.lower()

    def test_currency_format_positive(self):
        result = calculate("4 * 12.50")
        assert "$50.00" in result

    def test_large_number(self):
        result = calculate("9999 * 9999")
        assert "99980001" in result

    # ── run() wrapper tests ───────────────────────────────

    def test_run_basic(self):
        result = arun(run({"expression": "5 + 5"}))
        assert "10" in result

    def test_run_returns_expression_and_result(self):
        result = arun(run({"expression": "2 * 7"}))
        assert "2 * 7" in result
        assert "14" in result
