"""Open the MCP client inside the test's own task.

anyio cancel scopes (used by the stdio transport) must be entered and exited in
the same task, so an async *fixture* with teardown trips a RuntimeError under
pytest-asyncio. A decorator keeps setup and teardown in one task.
"""

import sys

from doc_mcp.client import MCPClient


def with_client(fn):
    async def wrapper():
        async with MCPClient(command=sys.executable, args=["-m", "doc_mcp.server"]) as c:
            await fn(c)

    # No functools.wraps: pytest would follow __wrapped__ and look for a `client` fixture.
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    return wrapper
