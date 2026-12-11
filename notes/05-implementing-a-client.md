# Lesson 5 — Implementing a Client

Two parts:
- **`ClientSession`** — the real connection (SDK)
- **`MCPClient`** — *our* wrapper that makes the session easy to use and **cleans up** connections automatically

During a tool-use turn, the CLI uses the client to **get tools → send to Claude**, and **execute tools Claude requests**.

```python
async def list_tools(self):
    result = await self.session().list_tools()
    return result.tools

async def call_tool(self, tool_name, tool_input):
    return await self.session().call_tool(tool_name, tool_input)
```

## Smoke test
```python
import sys
from doc_mcp.client import MCPClient

async with MCPClient(command=sys.executable, args=["-m", "doc_mcp.server"]) as client:
    print(await client.list_tools())
```

Then ask the chatbot *"What is the contents of report.pdf?"* — behind the scenes: tools listed → sent to Claude → Claude picks `read_doc_contents` → client runs it → result back to Claude → answer.

## At the workbench

Look inside the read result. The human-readable sentence lives in content[0].text. The client passes a tool result back to the calling application, which decides what to display.

[Open the session replay](../index.html)
