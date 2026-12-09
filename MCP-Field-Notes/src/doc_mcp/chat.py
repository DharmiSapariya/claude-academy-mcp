"""CLI chatbot that ties the whole course together.

    You  ──►  this app  ──►  Claude
                 │
            MCPClient  ──►  doc_mcp.server  (tools · resources · prompts)

Features
--------
* **Tools**      Claude can call ``read_doc_contents`` / ``edit_document`` (agentic loop).
* **Resources**  ``@plan.md`` mentions are resolved by *our code* and injected into the prompt.
* **Prompts**    ``/format plan.md`` pulls a server-authored prompt and sends it to Claude.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import sys

from anthropic import AsyncAnthropic
from dotenv import load_dotenv
from mcp import types

from .client import MCPClient

DEFAULT_MODEL = "claude-sonnet-5-5"
MENTION = re.compile(r"@([\w.\-]+)")


# --------------------------------------------------------------------------- #
# Helpers                                                                      #
# --------------------------------------------------------------------------- #
def to_anthropic_tools(tools: list[types.Tool]) -> list[dict]:
    """MCP tool schema -> Anthropic Messages API tool schema."""
    return [
        {"name": t.name, "description": t.description or "", "input_schema": t.inputSchema}
        for t in tools
    ]


def tool_result_text(result: types.CallToolResult | None) -> str:
    if result is None:
        return "No result"
    return json.dumps([c.text for c in result.content if isinstance(c, types.TextContent)])


async def inject_mentions(client: MCPClient, text: str, known_docs: list[str]) -> str:
    """Resolve ``@doc`` mentions via MCP *resources* and wrap them in <document> tags."""
    mentioned = [m for m in MENTION.findall(text) if m in known_docs]
    if not mentioned:
        return text
    blocks = []
    for doc_id in dict.fromkeys(mentioned):  # de-dupe, keep order
        content = await client.read_resource(f"docs://documents/{doc_id}")
        blocks.append(f'<document id="{doc_id}">\n{content}\n</document>')
    return (
        "The user mentioned these documents; their contents are included below:\n"
        + "\n".join(blocks)
        + f"\n\nUser query: {text}"
    )


def prompt_messages_to_anthropic(messages: list[types.PromptMessage]) -> list[dict]:
    out = []
    for m in messages:
        if isinstance(m.content, types.TextContent):
            out.append({"role": m.role, "content": m.content.text})
    return out


# --------------------------------------------------------------------------- #
# The agent loop                                                               #
# --------------------------------------------------------------------------- #
async def run_turn(
    llm: AsyncAnthropic, model: str, client: MCPClient, messages: list[dict]
) -> str:
    """Call Claude; while it asks for tools, run them through the MCP client."""
    tools = to_anthropic_tools(await client.list_tools())  # ListToolsRequest

    while True:
        response = await llm.messages.create(
            model=model, max_tokens=1000, messages=messages, tools=tools
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            print(f"  ⚙ tool: {block.name}({block.input})")
            try:  # CallToolRequest
                result = await client.call_tool(block.name, block.input)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_result_text(result),
                        "is_error": bool(result and result.isError),
                    }
                )
            except Exception as exc:  # noqa: BLE001
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": f"Error: {exc}",
                        "is_error": True,
                    }
                )
        messages.append({"role": "user", "content": results})


async def main() -> None:
    load_dotenv()
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY in your .env (see .env.example).")

    model = os.getenv("ANTHROPIC_MODEL", DEFAULT_MODEL)
    llm = AsyncAnthropic()
    messages: list[dict] = []

    async with MCPClient(command=sys.executable, args=["-m", "doc_mcp.server"]) as client:
        docs = await client.read_resource("docs://documents")
        prompts = {p.name for p in await client.list_prompts()}
        print(f"📄 docs: {', '.join(docs)}")
        print(f"✨ prompts: {', '.join('/' + p for p in sorted(prompts))}")
        print("Mention docs with @name · run prompts with /command doc · Ctrl-D to quit\n")

        while True:
            try:
                line = input("you › ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not line:
                continue

            if line.startswith("/"):  # user-controlled: MCP prompt
                parts = line[1:].split()
                name, *args = parts or [""]
                if name not in prompts or not args:
                    print(f"usage: /<{'|'.join(sorted(prompts))}> <doc_id>")
                    continue
                pmsgs = await client.get_prompt(name, {"doc_id": args[0]})
                messages.extend(prompt_messages_to_anthropic(pmsgs))
            else:  # app-controlled: MCP resource injection
                messages.append(
                    {"role": "user", "content": await inject_mentions(client, line, docs)}
                )

            print("claude ›", await run_turn(llm, model, client, messages), "\n")


if __name__ == "__main__":
    asyncio.run(main())


def main_sync() -> None:
    asyncio.run(main())
