"""
tests/test_throughput.py
Concurrency / throughput load test.
Simulates N concurrent WebSocket users, each sending a fixed conversation.
Determines max sustainable concurrency and breakpoint.

Run standalone:  python tests/test_throughput.py
Or via pytest:   pytest tests/test_throughput.py -v -s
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

# Acceptable latency thresholds
ACCEPTABLE_MEDIAN_TTFT = float(os.environ.get("ACCEPTABLE_TTFT", 5.0))
ACCEPTABLE_E2E         = float(os.environ.get("ACCEPTABLE_E2E", 30.0))

# Concurrency levels to test
CONCURRENCY_LEVELS = [1, 2, 3, 5]

# Messages each simulated user sends
USER_SCRIPT = [
    "Hello! What cakes do you have today?",
    "Do you deliver to postcode 2021?",
    "How much for 3 chocolate cakes?",
]


def is_server_up():
    if not HTTP_AVAILABLE:
        return False
    try:
        import httpx
        r = httpx.get(f"{BASE_URL}/health", timeout=5)
        return r.status_code == 200
    except Exception:
        return False


async def new_session_async() -> str:
    import httpx
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{BASE_URL}/session/new", timeout=10)
        r.raise_for_status()
        return r.json()["session_id"]


async def simulate_user(user_id: int, messages: list) -> dict:
    """Simulate one user sending a series of messages, returning per-turn stats."""
    turn_results = []

    try:
        session_id = await new_session_async()
        uri = f"{WS_URL}/ws/chat"

        async with websockets.connect(uri, ping_interval=None, close_timeout=5) as ws:
            for message in messages:
                t_send = time.perf_counter()
                ttft = None
                tokens = []
                token_times = []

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
                        e2e = t_recv - t_send
                        turn_results.append({
                            "ttft": ttft or e2e,
                            "e2e": e2e,
                            "error": False,
                        })
                        break

                    if "session_id" in msg and "event" in msg:
                        continue

    except Exception as e:
        turn_results.append({
            "ttft": None,
            "e2e": None,
            "error": True,
            "error_msg": str(e)
        })

    return {"user_id": user_id, "turns": turn_results}


async def run_concurrent(n_users: int) -> dict:
    """Run n_users concurrently, return aggregate stats."""
    tasks = [simulate_user(i, USER_SCRIPT) for i in range(n_users)]
    t_start = time.perf_counter()
    results = await asyncio.gather(*tasks)
    wall_time = time.perf_counter() - t_start

    ttfts = []
    e2es  = []
    errors = 0

    for user_result in results:
        for turn in user_result["turns"]:
            if turn.get("error"):
                errors += 1
            else:
                if turn["ttft"] is not None:
                    ttfts.append(turn["ttft"])
                if turn["e2e"] is not None:
                    e2es.append(turn["e2e"])

    total_turns = n_users * len(USER_SCRIPT)
    successful_turns = len(e2es)
    throughput = successful_turns / wall_time if wall_time > 0 else 0

    def pct(data, p):
        if not data:
            return 0
        s = sorted(data)
        return round(s[min(int(len(s) * p / 100), len(s) - 1)], 3)

    return {
        "n_users": n_users,
        "total_turns": total_turns,
        "successful_turns": successful_turns,
        "errors": errors,
        "error_rate": round(errors / total_turns, 3),
        "wall_time_s": round(wall_time, 2),
        "throughput_tps": round(throughput, 3),
        "ttft": {
            "mean":   round(statistics.mean(ttfts), 3) if ttfts else 0,
            "median": round(statistics.median(ttfts), 3) if ttfts else 0,
            "p90":    pct(ttfts, 90),
            "p99":    pct(ttfts, 99),
        },
        "e2e": {
            "mean":   round(statistics.mean(e2es), 3) if e2es else 0,
            "median": round(statistics.median(e2es), 3) if e2es else 0,
            "p90":    pct(e2es, 90),
            "p99":    pct(e2es, 99),
        },
        "acceptable": (
            (statistics.median(ttfts) <= ACCEPTABLE_MEDIAN_TTFT if ttfts else False) and
            (statistics.median(e2es) <= ACCEPTABLE_E2E if e2es else False) and
            errors == 0
        )
    }


@pytest.fixture(scope="module", autouse=True)
def require_deps():
    if not is_server_up():
        pytest.skip(f"Chatbot server not running at {BASE_URL}")
    if not WS_AVAILABLE:
        pytest.skip("websockets package not installed")


class TestThroughput:

    def _run(self, n: int) -> dict:
        return asyncio.get_event_loop().run_until_complete(run_concurrent(n))

    def test_concurrency_1(self):
        stats = self._run(1)
        print(f"\n[Concurrency 1] {json.dumps(stats, indent=2)}")
        pytest.throughput_1 = stats
        assert stats["errors"] == 0, "Errors at concurrency=1"

    def test_concurrency_2(self):
        stats = self._run(2)
        print(f"\n[Concurrency 2] {json.dumps(stats, indent=2)}")
        pytest.throughput_2 = stats

    def test_concurrency_3(self):
        stats = self._run(3)
        print(f"\n[Concurrency 3] {json.dumps(stats, indent=2)}")
        pytest.throughput_3 = stats

    def test_concurrency_5(self):
        stats = self._run(5)
        print(f"\n[Concurrency 5] {json.dumps(stats, indent=2)}")
        pytest.throughput_5 = stats

    def test_max_sustainable_concurrency(self):
        """Determine and report max sustainable concurrency."""
        max_sustainable = 0
        breakpoint_level = None

        for n in CONCURRENCY_LEVELS:
            stats = self._run(n)
            print(f"\n[Throughput sweep] concurrency={n}: "
                  f"TTFT_median={stats['ttft']['median']}s "
                  f"E2E_median={stats['e2e']['median']}s "
                  f"errors={stats['errors']}")
            if stats["acceptable"]:
                max_sustainable = n
            elif breakpoint_level is None:
                breakpoint_level = n

        print(f"\n[Throughput] Max sustainable concurrency: {max_sustainable}")
        print(f"[Throughput] Breakpoint: {breakpoint_level}")
        pytest.max_sustainable_concurrency = max_sustainable
        pytest.breakpoint_concurrency = breakpoint_level

        assert max_sustainable >= 1, "System cannot even sustain 1 concurrent user"


# ── Standalone runner ─────────────────────────────────────
if __name__ == "__main__":
    if not is_server_up():
        print(f"Server not running at {BASE_URL}. Start it first.")
        sys.exit(1)

    print(f"Running throughput sweep against {BASE_URL}")
    loop = asyncio.new_event_loop()
    results = {}

    for n in CONCURRENCY_LEVELS:
        print(f"\nTesting concurrency={n}...")
        stats = loop.run_until_complete(run_concurrent(n))
        results[n] = stats
        print(json.dumps(stats, indent=2))

    loop.close()

    with open("reports/throughput_raw.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nResults saved to reports/throughput_raw.json")
