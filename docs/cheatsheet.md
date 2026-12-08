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
```

## Gotchas
- Pin `mcp[cli]<2` (v2: `FastMCP` → `MCPServer`).
- Inspector needs Node.js ≥ 22.19.
- Resource MIME types drive client-side parsing.
- Clean up client sessions (`AsyncExitStack` / `async with`).
