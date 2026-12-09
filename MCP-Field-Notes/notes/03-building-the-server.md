# Lesson 3 — Building an MCP Server (Python SDK)

The SDK turns tool-writing from *hand-crafting JSON schemas* into *decorating a function*.

```python
from mcp.server.fastmcp import FastMCP
from pydantic import Field

mcp = FastMCP("DocumentMCP", log_level="ERROR")

@mcp.tool(name="read_doc_contents", description="Read the contents of a document and return it as a string.")
def read_document(doc_id: str = Field(description="Id of the document to read")):
    ...
```

## Why it's nice
- No manual JSON schema
- Type hints → validation
- `Field(description=…)` tells Claude what each arg means
- Python exceptions become tool errors
- Registration is automatic via decorators

## Project setup gotchas
- Install **`"mcp[cli]<2"`** — v2 renamed `FastMCP` → `MCPServer`, so the import breaks.
- Starter project is a CLI chatbot with both a client and a server (normally you'd build *one* or the other).

→ Code: [`src/doc_mcp/server.py`](../src/doc_mcp/server.py) — `read_doc_contents` + `edit_document` over an in-memory dict.

## At the workbench

Inspect the editor schema in exchange 1. All three argument names appear under required. Now compare the schema with the dictionary the client sends in exchange 3.

[Open the session replay](../index.html)
