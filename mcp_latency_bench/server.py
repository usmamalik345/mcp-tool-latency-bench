"""Minimal MCP-style stdio server: newline-delimited JSON-RPC 2.0.

Methods: initialize, tools/list, tools/call (tool "echo"). Not a full MCP implementation.
"""
import json
import sys


def handle(req):
    m, p = req.get("method"), req.get("params") or {}
    if m == "initialize":
        return {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                "serverInfo": {"name": "echo-server", "version": "0.1.0"}}
    if m == "tools/list":
        return {"tools": [{"name": "echo", "description": "Echo text back",
                           "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}}}]}
    if m == "tools/call":
        if p.get("name") != "echo":
            raise KeyError("unknown tool")
        text = (p.get("arguments") or {}).get("text", "")
        return {"content": [{"type": "text", "text": text}]}
    raise KeyError("method not found")


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            continue
        if "id" not in req:  # notification
            continue
        try:
            out = {"jsonrpc": "2.0", "id": req["id"], "result": handle(req)}
        except KeyError as e:
            out = {"jsonrpc": "2.0", "id": req["id"], "error": {"code": -32601, "message": str(e)}}
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
