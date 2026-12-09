"""MCP client wrapper — Lessons 2, 5, 7, 9.

Two layers:

* ``ClientSession``  — the real connection (from the MCP Python SDK)
* ``MCPClient``      — our thin wrapper that owns setup/cleanup of that session
"""

from __future__ import annotations

import json
from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl


class MCPClient:
    def __init__(
        self,
        command: str,
        args: list[str],
        env: dict[str, str] | None = None,
    ) -> None:
        self._command = command
        self._args = args
        self._env = env
        self._exit_stack = AsyncExitStack()
        self._session: ClientSession | None = None

    # -- session lifecycle --------------------------------------------------- #
    def session(self) -> ClientSession:
        if self._session is None:
            raise ConnectionError(
                "Client session not initialized. Use `async with MCPClient(...)`."
            )
        return self._session

    async def connect(self) -> None:
        params = StdioServerParameters(
            command=self._command, args=self._args, env=self._env
        )
        read, write = await self._exit_stack.enter_async_context(stdio_client(params))
        self._session = await self._exit_stack.enter_async_context(
            ClientSession(read, write)
        )
        await self._session.initialize()

    async def cleanup(self) -> None:
        await self._exit_stack.aclose()
        self._session = None

    async def __aenter__(self) -> "MCPClient":
        await self.connect()
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.cleanup()

    # -- Lesson 5: tools ------------------------------------------------------ #
    async def list_tools(self) -> list[types.Tool]:
        """ListToolsRequest -> ListToolsResult"""
        result = await self.session().list_tools()
        return result.tools

    async def call_tool(
        self, tool_name: str, tool_input: dict
    ) -> types.CallToolResult | None:
        """CallToolRequest -> CallToolResult"""
        return await self.session().call_tool(tool_name, tool_input)

    # -- Lesson 7: resources -------------------------------------------------- #
    async def read_resource(self, uri: str) -> Any:
        """ReadResourceRequest -> ReadResourceResult (parsed by MIME type)."""
        result = await self.session().read_resource(AnyUrl(uri))
        resource = result.contents[0]

        if isinstance(resource, types.TextResourceContents):
            if resource.mimeType == "application/json":
                return json.loads(resource.text)
            return resource.text
        return resource

    # -- Lesson 9: prompts ---------------------------------------------------- #
    async def list_prompts(self) -> list[types.Prompt]:
        result = await self.session().list_prompts()
        return result.prompts

    async def get_prompt(self, prompt_name: str, args: dict[str, str]):
        """Arguments become keyword args of the server's prompt function."""
        result = await self.session().get_prompt(prompt_name, args)
        return result.messages


async def _demo() -> None:
    async with MCPClient(command="uv", args=["run", "src/doc_mcp/server.py"]) as client:
        print(await client.list_tools())


if __name__ == "__main__":
    import asyncio

    asyncio.run(_demo())
