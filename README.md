# mcp-tool-latency-bench

A tiny, dependency-free Python CLI that measures per-call round-trip latency (p50/p95/p99) of a stdio JSON-RPC 2.0 tool server, the transport style used by MCP. It ships with a minimal built-in echo server (`initialize`, `tools/list`, `tools/call` for an `echo` tool). It is **not** a full MCP implementation or an MCP conformance test.

## What it measures
Client writes one newline-delimited JSON request, waits for the one-line response, and times that with `time.perf_counter()`. This covers JSON encode/decode on both sides plus pipe and process-scheduling overhead. It does not include network or any real tool work. Percentiles use nearest-rank.

## Run
```
python3 -m mcp_latency_bench.cli -n 5000 --payloads 32,1024,16384
# or after pip install .:  mcp-latency-bench -n 5000
# benchmark your own server (must answer tools/call "echo"):
python3 -m mcp_latency_bench.cli --server "node my_server.js"
```
Tests: `pip install pytest && pytest` (4 tests, passing).

## Real results (2026-12-13)
Machine: Intel(R) Xeon(R) Processor, 8 logical cores, Linux 6.12.115+, Python 3.13.5
Calls per row: 5000 (after 200 warmup)

| payload (bytes) | p50 ms | p95 ms | p99 ms | mean ms | min ms | max ms |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 0.0196 | 0.0238 | 0.0387 | 0.0214 | 0.0188 | 0.5246 |
| 1024 | 0.0257 | 0.0299 | 0.0477 | 0.0267 | 0.0172 | 0.5374 |
| 16384 | 0.1138 | 0.1666 | 0.3514 | 0.1232 | 0.1003 | 0.6752 |

Run on a shared cloud Linux box (other processes were running), single run, so treat as indicative, not definitive.

Note: an early version read the server's stdout unbuffered (`bufsize=0`), which makes `readline()` do one syscall per byte. That inflated latency roughly 3x at 32 B, 12x at 1 KB and 40x at 16 KB (first run: p50 0.050 / 0.324 / 4.49 ms). Switching to buffered reads gave the numbers above. Client-side I/O choices can dominate what looks like "tool latency".

Author: [Osama Malik](https://osamamalik.me), AI Agent Engineer in Islamabad, Pakistan. More benchmarks and write-ups: [osamamalik.me/blog](https://osamamalik.me/blog/). License: MIT.
