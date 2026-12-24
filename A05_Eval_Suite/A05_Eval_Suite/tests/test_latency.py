"""
tests/test_latency.py
Measures TTFT, inter-token latency, and end-to-end response time
across four scenarios: simple dialogue, RAG-only, tool-only, mixed.

Requires the chatbot WebSocket API to be running.
Set CHATBOT_URL (default: ws://localhost:8000) before running.
"""
import os
import sys
import json
import time
import asyncio
import statistics
import pytest

try:
    import websockets
    WS_AVAILABLE = True
except ImportError:
    WS_AVAILABLE = False

try:
    import httpx
    HTTP_AVAILABLE = True
except ImportError:
    HTTP_AVAILABLE = False

BASE_URL = os.environ.get("CHATBOT_URL", "http://localhost:8000")
WS_URL   = BASE_URL.replace("http://", "ws://").replace("https://", "wss://")
TRIALS   = 30  # per scenario — reduced to 10 for fast runs; set env EVAL_TRIALS to override
TRIALS   = int(os.environ.get("EVAL_TRIALS", TRIALS))
TIMEOUT  = 120  # seconds per request


def is_server_up():
    if not HTTP_AVAILABLE:
        return False
    try:
        import httpx
        r = httpx.get(f"{BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


def new_session_http() -> str:
    import httpx
    r = httpx.post(f"{BASE_URL}/session/new", timeout=10)
    r.raise_for_status()
    return r.json()["session_id"]


async def ws_chat_timed(session_id: str, message: str) -> dict:
    """
    Send a message via WebSocket, measure:
      - TTFT (time to first token)
      - inter_token_latencies (list)
      - e2e (end-to-end)
    """
    uri = f"{WS_URL}/ws/chat"
    t_send = time.perf_counter()
    ttft = None
    tokens = []
    token_times = []
    total_latency = 0.0

    async with websockets.connect(uri, ping_interval=None, close_timeout=5) as ws:
        payload = json.dumps({"session_id": session_id, "message": message})
        await ws.send(payload)

        async for raw in ws:
            t_recv = time.perf_counter()
            msg = json.loads(raw)

            if "token" in msg:
                token = msg["token"]
                if ttft is None and token.strip():
                    ttft = t_recv - t_send
                tokens.append(token)
                token_times.append(t_recv)

            if msg.get("done"):
                total_latency = msg.get("latency", t_recv - t_send)
                break

            if "session_id" in msg and "event" in msg:
                continue  # session_created event

    e2e = time.perf_counter() - t_send

    inter_token = []
    for i in range(1, len(token_times)):
        inter_token.append(token_times[i] - token_times[i - 1])

    return {
        "ttft": ttft or e2e,
        "e2e": e2e,
        "inter_token_mean": statistics.mean(inter_token) if inter_token else 0,
        "token_count": len(tokens),
        "server_latency": total_latency,
    }


def percentile(data, p):
    if not data:
        return 0
    sorted_data = sorted(data)
    idx = int(len(sorted_data) * p / 100)
    return sorted_data[min(idx, len(sorted_data) - 1)]


def run_scenario(message: str, n: int = TRIALS) -> dict:
    """Run n trials of a single-turn conversation, return stats."""
    loop = asyncio.new_event_loop()

    results = []
    for _ in range(n):
        try:
            session_id = new_session_http()
            data = loop.run_until_complete(
                asyncio.wait_for(ws_chat_timed(session_id, message), timeout=TIMEOUT)
            )
            results.append(data)
        except Exception as e:
            print(f"  [trial error] {e}")

    loop.close()

    if not results:
        return {"error": "All trials failed", "n": 0}

    ttfts = [r["ttft"] for r in results]
    e2es  = [r["e2e"]  for r in results]

    return {
        "n": len(results),
        "ttft": {
            "mean":   round(statistics.mean(ttfts), 3),
            "median": round(statistics.median(ttfts), 3),
            "p90":    round(percentile(ttfts, 90), 3),
            "p99":    round(percentile(ttfts, 99), 3),
        },
        "e2e": {
            "mean":   round(statistics.mean(e2es), 3),
            "median": round(statistics.median(e2es), 3),
            "p90":    round(percentile(e2es, 90), 3),
            "p99":    round(percentile(e2es, 99), 3),
        },
        "inter_token_mean": round(
            statistics.mean(r["inter_token_mean"] for r in results if r["inter_token_mean"] > 0), 3
        ) if any(r["inter_token_mean"] > 0 for r in results) else 0,
    }


@pytest.fixture(scope="module", autouse=True)
def require_server():
    if not is_server_up():
        pytest.skip(f"Chatbot server not running at {BASE_URL}")
    if not WS_AVAILABLE:
        pytest.skip("websockets package not installed")


class TestLatency:

    ACCEPTABLE_MEDIAN_TTFT = float(os.environ.get("ACCEPTABLE_TTFT", 5.0))   # seconds
    ACCEPTABLE_MEDIAN_E2E  = float(os.environ.get("ACCEPTABLE_E2E", 30.0))  # seconds

    def test_scenario_a_simple_dialogue(self):
        """No RAG, no tool — simple greeting."""
        message = "Hi there!"
        stats = run_scenario(message, n=TRIALS)
        print(f"\n[Scenario A - Simple] {json.dumps(stats, indent=2)}")
        pytest.latency_simple = stats
        assert "error" not in stats, stats.get("error")
        assert stats["ttft"]["median"] <= self.ACCEPTABLE_MEDIAN_TTFT, \
            f"Median TTFT too high: {stats['ttft']['median']}s"

    def test_scenario_b_rag_only(self):
        """RAG retrieval required — allergen question."""
        message = "Do you have gluten-free cakes? What ingredients do they contain?"
        stats = run_scenario(message, n=TRIALS)
        print(f"\n[Scenario B - RAG] {json.dumps(stats, indent=2)}")
        pytest.latency_rag = stats
        assert "error" not in stats, stats.get("error")

    def test_scenario_c_tool_only(self):
        """Single tool call — delivery zone."""
        message = "Do you deliver to postcode 2021?"
        stats = run_scenario(message, n=TRIALS)
        print(f"\n[Scenario C - Tool] {json.dumps(stats, indent=2)}")
        pytest.latency_tool = stats
        assert "error" not in stats, stats.get("error")

    def test_scenario_d_mixed(self):
        """Mixed: RAG + tool — delivery + allergen question."""
        message = "Do you deliver to 2025? Also, are your chocolate cakes nut-free?"
        stats = run_scenario(message, n=TRIALS)
        print(f"\n[Scenario D - Mixed] {json.dumps(stats, indent=2)}")
        pytest.latency_mixed = stats
        assert "error" not in stats, stats.get("error")

    def test_e2e_within_acceptable_threshold(self):
        """End-to-end median must stay within acceptable threshold for simple turns."""
        message = "Hello!"
        stats = run_scenario(message, n=5)
        print(f"\n[E2E Threshold Check] median={stats['e2e']['median']}s")
        assert stats["e2e"]["median"] <= self.ACCEPTABLE_MEDIAN_E2E, \
            f"Median E2E too high: {stats['e2e']['median']}s"
