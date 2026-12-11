"""MCP with the SDK taken away.

Spawns the server as a plain subprocess and speaks JSON-RPC 2.0 to it over
stdin/stdout by hand: one JSON object per line, no framing library. This is
what ClientSession is doing underneath, including the handshake I never saw
until I stopped using the SDK.

    python examples/wire_trace.py
"""

import json
import subprocess
import sys

proc = subprocess.Popen(
    [sys.executable, "-m", "doc_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
)
_next_id = 0


def send(obj: dict) -> None:
    print("  client ->", json.dumps(obj))
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def call(method: str, params: dict | None = None) -> dict:
    """A request carries an id and gets exactly one response with the same id."""
    global _next_id
    _next_id += 1
    send({"jsonrpc": "2.0", "id": _next_id, "method": method, "params": params or {}})
    reply = json.loads(proc.stdout.readline())
    assert reply["id"] == _next_id
    short = json.dumps(reply)
    print("  server ->", short if len(short) < 260 else short[:257] + "...")
    return reply


def step(title: str) -> None:
    print(f"\n# {title}")


step("1. initialize: both sides announce what they can do")
hello = call("initialize", {
    "protocolVersion": "2025-06-18",
    "capabilities": {},
    "clientInfo": {"name": "wire-trace", "version": "0"},
})
print("  -> server speaks protocol", hello["result"]["protocolVersion"],
      "and offers:", sorted(hello["result"]["capabilities"]))

step("2. initialized: a notification. No id, so no reply is allowed")
send({"jsonrpc": "2.0", "method": "notifications/initialized"})

step("3. tools/list  (ListToolsRequest)")
tools = call("tools/list")["result"]["tools"]
print("  ->", [t["name"] for t in tools])

step("4. tools/call  (CallToolRequest)")
call("tools/call", {"name": "read_doc_contents", "arguments": {"doc_id": "plan.md"}})

step("5. a failing tool is still a *successful* JSON-RPC response")
r = call("tools/call", {"name": "read_doc_contents", "arguments": {"doc_id": "nope.md"}})
print("  -> no 'error' key; the failure lives in result.isError =", r["result"]["isError"])

step("6. resources/read")
call("resources/read", {"uri": "docs://documents/spec.txt"})

step("7. prompts/get")
call("prompts/get", {"name": "format", "arguments": {"doc_id": "plan.md"}})

step("8. a genuine protocol error, for contrast: unknown method")
r = call("does/not/exist")
print("  -> top-level 'error' key this time, code", r["error"]["code"])

proc.stdin.close()
proc.wait(timeout=5)
