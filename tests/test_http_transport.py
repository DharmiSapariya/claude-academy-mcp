"""Same server, same client wrapper, different transport."""

import socket
import subprocess
import sys
import time

import pytest

from doc_mcp.client import MCPClient


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_for(port: int, proc: subprocess.Popen) -> None:
    for _ in range(100):
        if proc.poll() is not None:
            raise RuntimeError("server exited early")
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("server never came up")


@pytest.mark.asyncio
async def test_streamable_http_matches_stdio():
    port = _free_port()
    proc = subprocess.Popen(
        [sys.executable, "-m", "doc_mcp.server", "--http", "--port", str(port)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        _wait_for(port, proc)
        async with MCPClient(url=f"http://127.0.0.1:{port}/mcp") as client:
            assert {t.name for t in await client.list_tools()} == {"read_doc_contents", "edit_document"}
            assert "report.pdf" in await client.read_resource("docs://documents")
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def test_client_needs_exactly_one_transport():
    with pytest.raises(ValueError):
        MCPClient()
    with pytest.raises(ValueError):
        MCPClient(command="x", url="http://y")
