# MCP Field Notes

Notes, a working MCP server/client, and some experiments from Claude Academy's *Introduction to Model Context Protocol*. I passed it on Dec 8, 2026 and then kept going, because watching a course isn't the same as knowing how the thing behaves.

<p align="center"><img src="assets/badge.png" width="420" alt="Claude Academy badge: Introduction to Model Context Protocol"></p>

## The question this repo answers

If a tool edits a document, will a resource read of the same document see the change? Yes: both handlers share one dictionary in the running server. But I didn't want to take that on faith, so there are three ways to watch it happen:

| How | Command |
|---|---|
| In the browser, predict then reveal. 7 recorded exchanges, works offline. | open `index.html` |
| In the terminal, same exchanges against a live server, then free play. | `python -m doc_mcp.lab` |
| With no SDK at all, hand-written JSON-RPC down a pipe. | `python examples/wire_trace.py` |

```
$ python examples/wire_trace.py
client -> {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "read_doc_contents", "arguments": {"doc_id": "nope.md"}}}
server -> {"jsonrpc": "2.0", "id": 4, "result": {"content": [{"type": "text", "text": "Error executing tool ... not found"}], "isError": true}}
```

## What's in here

```
You ── text, @plan.md, /format plan.md ──▶ chat.py ──▶ Claude API
                                             │  ▲ tool_use
                                         client.py (MCPClient)
                                             │  stdio  or  HTTP
                                         server.py (FastMCP)
                          tools · resources · prompts ──▶ in-memory dict
```

- **Server** (`src/doc_mcp/server.py`): 2 tools, 2 resources (a direct one and a templated one), 1 prompt. Runs on stdio by default or `--http` for streamable HTTP.
- **Client** (`client.py`): one wrapper, either transport. Parses resources by MIME type.
- **Chat** (`chat.py`): the agent loop. `@doc` mentions become resources, `/format doc` becomes a prompt, and Claude's tool calls go through the client.
- **Notes** (`notes/`): the nine lessons in my own words, each with a "at the workbench" experiment.
- **Tests** (`tests/`): 19, no API key needed.

## Beyond the course

The course stops at "it works". These are the things I added to find out how it actually works.

- **Raw JSON-RPC trace.** Shows the `initialize` handshake the SDK hides, and that `initialized` is a notification with no reply.
- **HTTP transport.** The course says MCP is transport agnostic. `tests/test_http_transport.py` runs the same client against the same server over HTTP to check that claim.
- **Agent loop tested without Claude.** `tests/test_agent_loop.py` scripts a fake Claude to verify tool results go back with the right `tool_use_id`, and that errors are flagged `is_error`.
- **Fixed a bug in the course server.** `edit_document` reported success when `old_str` didn't match anything. Claude would then tell the user it had made an edit that never happened. It now raises.
- **Tool annotations.** The reader is marked `readOnlyHint`, the editor `destructiveHint`.

## Things that surprised me

1. **A failed tool is not a protocol error.** Reading `nope.md` returns a normal response with `result.isError: true`. A top-level `error` key means the protocol itself failed. Client code has to check both.
2. **Unknown method gives `-32602`.** The spec says `-32601` (method not found). The Python SDK 1.30 answers with "Invalid request parameters". Check `wire_trace.py` step 8 yourself.
3. **State lives in the server process.** Edits last until the server restarts. Each stdio client spawns its own server, so two clients never share edits.
4. **Fixtures vs anyio.** Opening the client in an async pytest fixture raised a cancel-scope error, because the stdio transport must enter and exit in the same task. `tests/helpers.py` uses a decorator instead.
5. **SDK v2 renames `FastMCP`.** Hence `mcp[cli]>=1.12,<2`.

## Run it

Python 3.10+.

```sh
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
make test      # 19 passing
make lab       # guided session, no API key
make demo      # tour of all three primitives
make http      # server on http://127.0.0.1:8000/mcp
make inspect   # MCP Inspector (Node 22.19+)
make chat      # Claude CLI: copy .env.example to .env, add your key
```

Try this in `make lab` free play: use `tools/call` to change *delivery* to *launch*, then prove it with a second `resources/read`.

## Lessons

| # | Lesson | One line |
|---|---|---|
| 1 | [Introducing MCP](notes/01-introducing-mcp.md) | Someone else writes the tool schemas |
| 2 | [MCP clients](notes/02-mcp-clients.md) | Transport-agnostic; List and Call messages |
| 3 | [Building the server](notes/03-building-the-server.md) | Decorators replace hand-written JSON schema |
| 4 | [The inspector](notes/04-the-inspector.md) | Test a server without an app |
| 5 | [Implementing a client](notes/05-implementing-a-client.md) | `list_tools()` and `call_tool()` |
| 6 | [Defining resources](notes/06-defining-resources.md) | Direct vs templated URIs |
| 7 | [Accessing resources](notes/07-accessing-resources.md) | MIME type decides parsing |
| 8 | [Defining prompts](notes/08-defining-prompts.md) | Tested prompts as reusable commands |
| 9 | [Prompts in the client](notes/09-prompts-in-the-client.md) | Tool = model, resource = app, prompt = user |

More: [architecture](docs/architecture.md) · [cheat sheet](docs/cheatsheet.md) · [badge](assets/badge.pdf) · [verify it](https://academy.claude.com/verify/9f30af417c71a4dcd4aff5f9f1cefd39) · [MIT license](LICENSE)

Based on the Claude Academy course project and videos; the notes, experiments and extensions are mine.
