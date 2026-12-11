# MCP Cheat Sheet

## Primitives
| | Tools | Resources | Prompts |
|---|---|---|---|
| Controlled by | Model | App | User |
| Analogy | `POST` / actions | `GET` / data | Slash commands |
| Server decorator | `@mcp.tool` | `@mcp.resource(uri)` | `@mcp.prompt` |
| Client list | `list_tools()` | `read_resource("…://list")` | `list_prompts()` |
| Client use | `call_tool(name, args)` | `read_resource(uri)` | `get_prompt(name, args)` |
| Wire messages | `ListTools*` / `CallTool*` | `ReadResource*` | `ListPrompts*` / `GetPrompt*` |

## Commands
```bash
pip install -e ".[dev]"                                          # install
pytest -q                                                        # test
npx @modelcontextprotocol/inspector python -m doc_mcp.server     # inspect
python -m doc_mcp                                                # chat
python -m doc_mcp.server --http --port 8000                      # HTTP at /mcp
```

## Wire facts (verified in `examples/wire_trace.py`)
- Stdio framing is one JSON-RPC object per line.
- Handshake: `initialize` request, then an `initialized` notification (no `id`, no reply).
- A tool that raises still returns a normal response with `result.isError = true`. A top-level `error` means the *protocol* failed.
- The Python SDK answered an unknown method with `-32602`, not the spec's `-32601`.

## Gotchas
- Pin `mcp[cli]<2` (v2: `FastMCP` → `MCPServer`).
- Inspector needs Node.js ≥ 22.19.
- Resource MIME types drive client-side parsing.
- `edit_document` must fail when `old_str` is missing, or Claude reports edits that never happened.
- Clean up client sessions (`AsyncExitStack` / `async with`).
