# Lesson 5 — Implementing a Client

Two parts:
- **`ClientSession`** — the real connection (SDK)
- **`MCPClient`** — *our* wrapper that makes the session easy to use and **cleans up** connections automatically

Our CLI uses the client at exactly two points: **get tools → send to Claude**, and **execute tools Claude requests**.

```python
async def list_tools(self):
    result = await self.session().list_tools()
    return result.tools

async def call_tool(self, tool_name, tool_input):
    return await self.session().call_tool(tool_name, tool_input)
```

## Smoke test
```python
async with MCPClient(command="uv", args=["run", "mcp_server.py"]) as client:
    print(await client.list_tools())
```

Then ask the chatbot *"What is the contents of report.pdf?"* — behind the scenes: tools listed → sent to Claude → Claude picks `read_doc_contents` → client runs it → result back to Claude → answer.
