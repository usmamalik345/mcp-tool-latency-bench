import argparse
import shlex
import sys

from .bench import machine_info, markdown, run


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mcp-latency-bench",
                                 description="Benchmark per-call latency of a stdio JSON-RPC tool server.")
    ap.add_argument("-n", "--calls", type=int, default=2000)
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--payloads", default="32,1024,16384", help="comma-separated payload sizes in bytes")
    ap.add_argument("--server", help="custom server command (must support tools/call 'echo'); default: built-in echo server")
    a = ap.parse_args(argv)
    cmd = shlex.split(a.server) if a.server else [sys.executable, "-m", "mcp_latency_bench.server"]
    rows = [(int(p), run(cmd, a.calls, a.warmup, int(p))) for p in a.payloads.split(",")]
    print(markdown(rows, machine_info(), a.calls, a.warmup))


if __name__ == "__main__":
    main()
