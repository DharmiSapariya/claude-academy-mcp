"""Tour of all three MCP primitives — no Anthropic API key needed.

    python examples/demo_no_api_key.py
"""

import asyncio
import sys

from doc_mcp.client import MCPClient


async def main() -> None:
    async with MCPClient(command=sys.executable, args=["-m", "doc_mcp.server"]) as c:
        print("── TOOLS (model-controlled) ──")
        for t in await c.list_tools():
            print(f"  • {t.name}: {t.description}")
        r = await c.call_tool("read_doc_contents", {"doc_id": "plan.md"})
        print("  read  →", r.content[0].text)
        await c.call_tool(
            "edit_document",
            {"doc_id": "plan.md", "old_str": "implementation", "new_str": "delivery"},
        )
        r = await c.call_tool("read_doc_contents", {"doc_id": "plan.md"})
        print("  edit  →", r.content[0].text)

        print("\n── RESOURCES (app-controlled) ──")
        print("  docs://documents          →", await c.read_resource("docs://documents"))
        print("  docs://documents/spec.txt →", await c.read_resource("docs://documents/spec.txt"))

        print("\n── PROMPTS (user-controlled) ──")
        for p in await c.list_prompts():
            print(f"  • /{p.name}: {p.description}")
        msgs = await c.get_prompt("format", {"doc_id": "report.pdf"})
        print("  /format report.pdf →", msgs[0].content.text.strip().splitlines()[0])


if __name__ == "__main__":
    asyncio.run(main())
