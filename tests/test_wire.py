"""Speak raw JSON-RPC to the server: no SDK on the client side."""

import json
import subprocess
import sys


def _session():
    proc = subprocess.Popen(
        [sys.executable, "-m", "doc_mcp.server"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
    )

    def call(i, method, params=None):
        msg = {"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}
        proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()
        return json.loads(proc.stdout.readline())

    def notify(method):
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        proc.stdin.flush()

    return proc, call, notify


def test_handshake_then_tool_call_over_raw_jsonrpc():
    proc, call, notify = _session()
    try:
        init = call(1, "initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "t", "version": "0"},
        })
        assert {"tools", "resources", "prompts"} <= set(init["result"]["capabilities"])
        notify("notifications/initialized")
        reply = call(2, "tools/call", {"name": "read_doc_contents",
                                       "arguments": {"doc_id": "plan.md"}})
        assert reply["id"] == 2 and "steps for the project" in reply["result"]["content"][0]["text"]
    finally:
        proc.stdin.close()
        proc.wait(timeout=5)


def test_tool_failure_is_a_result_but_unknown_method_is_a_protocol_error():
    proc, call, notify = _session()
    try:
        call(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                               "clientInfo": {"name": "t", "version": "0"}})
        notify("notifications/initialized")
        bad_tool = call(2, "tools/call", {"name": "read_doc_contents",
                                          "arguments": {"doc_id": "nope"}})
        assert "error" not in bad_tool and bad_tool["result"]["isError"] is True
        bad_method = call(3, "nope/nope")
        assert "error" in bad_method and "result" not in bad_method
    finally:
        proc.stdin.close()
        proc.wait(timeout=5)
