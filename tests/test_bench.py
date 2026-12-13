import sys
from mcp_latency_bench.bench import percentile, summarize, run, markdown, machine_info


def test_percentile_nearest_rank():
    v = list(range(1, 101))
    assert percentile(v, 50) == 50
    assert percentile(v, 95) == 95
    assert percentile(v, 99) == 99
    assert percentile([7], 99) == 7


def test_summarize_order():
    s = summarize([3, 1, 2, 10])
    assert s["min"] == 1 and s["max"] == 10 and s["p50"] <= s["p95"] <= s["p99"]


def test_run_against_builtin_server():
    s = run([sys.executable, "-m", "mcp_latency_bench.server"], calls=50, warmup=5, payload=16)
    assert s["n"] == 50 and s["min"] > 0


def test_markdown_table():
    s = summarize([1.0, 2.0, 3.0])
    out = markdown([(8, s)], machine_info(), 3, 0)
    assert "| 8 |" in out and "p99 ms" in out
