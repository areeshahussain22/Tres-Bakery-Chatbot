# benchmark_rag_tools.py — Benchmarks RAG retrieval and tool call latency
# Run: python benchmark_rag_tools.py
# Must be run with uvicorn NOT running (standalone script)

import asyncio
import time
import statistics

import rag
from tool_orchestrator import execute_tool

TEST_QUERIES = [
    "do you deliver to postcode 2021?",
    "what cakes do you have?",
    "do you have vegan options?",
    "how much is a wedding cake?",
    "what are your opening hours?",
    "can I get a custom birthday cake?",
    "do you have nut-free options?",
    "what is the delivery fee?",
]

async def benchmark_rag(n_runs=8):
    print("\n── RAG Retrieval Benchmark ──────────────────")
    latencies = []

    for i, query in enumerate(TEST_QUERIES):
        t = time.time()
        chunks = rag.retrieve(query)
        elapsed = round(time.time() - t, 4)
        latencies.append(elapsed)
        cache = "CACHE" if i > 0 and elapsed < 0.01 else "FRESH"
        print(f"  [{cache}] '{query[:45]}' → {len(chunks)} chunks in {elapsed}s")

    print(f"\n  Average : {statistics.mean(latencies):.4f}s")
    print(f"  Min     : {min(latencies):.4f}s")
    print(f"  Max     : {max(latencies):.4f}s")
    print(f"  Target  : <0.200s per retrieval ✓" if max(latencies) < 0.2 else f"  WARNING : Max exceeded 0.2s")
    return latencies

async def benchmark_tools():
    print("\n── Tool Call Benchmark ──────────────────────")

    tool_tests = [
        ("calculator",    {"expression": "3 * 4.50 + 2 * 3.00"}),
        ("calculator",    {"expression": "12 * 3.50"}),
        ("delivery_zone", {"postcode": "2021"}),
        ("delivery_zone", {"postcode": "2021"}),  # second call hits cache
        ("delivery_zone", {"postcode": "2050"}),
        ("order_lookup",  {"query_type": "by_order_id", "value": "ABC123"}),
        ("order_lookup",  {"query_type": "by_name",     "value": "Sarah"}),
        ("crm",           {"operation": "get_user", "user_id": "test_user"}),
        ("crm",           {"operation": "update_user", "user_id": "test_user",
                           "field": "name", "value": "Test User"}),
    ]

    latencies = []
    for tool_name, args in tool_tests:
        t = time.time()
        result = await execute_tool(tool_name, args)
        elapsed = round(time.time() - t, 4)
        latencies.append(elapsed)
        print(f"  {tool_name:<15} → {elapsed}s | {str(result)[:60]}")

    print(f"\n  Average : {statistics.mean(latencies):.4f}s")
    print(f"  Max     : {max(latencies):.4f}s")
    print(f"  Target  : <0.500s per tool call ✓" if max(latencies) < 0.5 else f"  WARNING : Some tools slow")
    return latencies

async def benchmark_concurrent_rag(n_users=5):
    print(f"\n── Concurrent RAG ({n_users} simultaneous users) ──")

    async def single_user(uid):
        query = TEST_QUERIES[uid % len(TEST_QUERIES)]
        t = time.time()
        chunks = await asyncio.get_event_loop().run_in_executor(
            None, rag.retrieve, query
        )
        return round(time.time() - t, 4)

    t_start = time.time()
    tasks = [single_user(i) for i in range(n_users)]
    results = await asyncio.gather(*tasks)
    wall_clock = round(time.time() - t_start, 4)

    for i, lat in enumerate(results):
        print(f"  User {i+1}: {lat}s")

    print(f"\n  Wall clock (all {n_users} users): {wall_clock}s")
    print(f"  Avg per user                  : {statistics.mean(results):.4f}s")
    print(f"  Concurrent target <2s         : {'✓' if wall_clock < 2.0 else '✗'}")

async def main():
    print("=" * 55)
    print("  Tres Bakery — RAG + Tool Latency Benchmark")
    print("=" * 55)

    rag_lats  = await benchmark_rag()
    tool_lats = await benchmark_tools()
    await benchmark_concurrent_rag(n_users=5)

    # Combined overhead check
    avg_rag  = statistics.mean(rag_lats)
    avg_tool = statistics.mean(tool_lats)
    combined = avg_rag + avg_tool

    print(f"\n── Combined Overhead Summary ────────────────")
    print(f"  Avg RAG retrieval : {avg_rag:.4f}s")
    print(f"  Avg tool call     : {avg_tool:.4f}s")
    print(f"  Combined avg      : {combined:.4f}s")
    print(f"  Target <2.000s    : {'✓ PASS' if combined < 2.0 else '✗ FAIL'}")
    print("=" * 55)

if __name__ == "__main__":
    asyncio.run(main())