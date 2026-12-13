import json
import math
import platform
import subprocess
import sys
import time


def percentile(sorted_vals, q):
    """Nearest-rank percentile, q in (0,100]."""
    if not sorted_vals:
        raise ValueError("empty")
    k = max(1, math.ceil(q / 100 * len(sorted_vals)))
    return sorted_vals[k - 1]


def summarize(ms):
    s = sorted(ms)
    return {"n": len(s), "min": s[0], "mean": sum(s) / len(s), "p50": percentile(s, 50),
            "p95": percentile(s, 95), "p99": percentile(s, 99), "max": s[-1]}


class Client:
    def __init__(self, cmd):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.r = self.p.stdout
        self.i = 0

    def call(self, method, params=None):
        self.i += 1
        msg = {"jsonrpc": "2.0", "id": self.i, "method": method, "params": params or {}}
        self.p.stdin.write((json.dumps(msg) + "\n").encode())
        self.p.stdin.flush()
        resp = json.loads(self.r.readline())
        if resp.get("id") != self.i or "error" in resp:
            raise RuntimeError(f"bad response: {resp}")
        return resp

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=5)


def run(cmd, calls=2000, warmup=200, payload=32):
    c = Client(cmd)
    try:
        c.call("initialize")
        text = "x" * payload
        args = {"name": "echo", "arguments": {"text": text}}
        for _ in range(warmup):
            c.call("tools/call", args)
        ms = []
        for _ in range(calls):
            t = time.perf_counter()
            r = c.call("tools/call", args)
            ms.append((time.perf_counter() - t) * 1000)
        assert r["result"]["content"][0]["text"] == text
    finally:
        c.close()
    return summarize(ms)


def machine_info():
    cpu = platform.processor() or "unknown"
    try:
        for l in open("/proc/cpuinfo"):
            if l.startswith("model name"):
                cpu = l.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    import os
    return {"os": f"{platform.system()} {platform.release()}", "cpu": cpu,
            "cores": os.cpu_count(), "python": platform.python_version()}


def markdown(rows, info, calls, warmup):
    out = [f"Machine: {info['cpu']}, {info['cores']} logical cores, {info['os']}, Python {info['python']}",
           f"Calls per row: {calls} (after {warmup} warmup)", "",
           "| payload (bytes) | p50 ms | p95 ms | p99 ms | mean ms | min ms | max ms |",
           "|---:|---:|---:|---:|---:|---:|---:|"]
    for payload, s in rows:
        out.append(f"| {payload} | {s['p50']:.4f} | {s['p95']:.4f} | {s['p99']:.4f} | "
                   f"{s['mean']:.4f} | {s['min']:.4f} | {s['max']:.4f} |")
    return "\n".join(out)
