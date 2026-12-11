<img src="assets/badge-small.png" align="right" width="160" alt="Claude Academy badge: Introduction to Model Context Protocol, Dharmi Sapariya">

# MCP Field Notes

I finished Claude Academy's *Introduction to Model Context Protocol* on December 8, 2026 ([badge](https://academy.claude.com/verify/9f30af417c71a4dcd4aff5f9f1cefd39)). The course gets you to a working chatbot, and I came out of it able to follow along but not able to say what actually goes over the wire or what happens when something breaks. So I kept the course project, wrote up each lesson, and spent a few evenings poking at it until I could answer those questions.

This repo is that: the notes, a small document server and client, and the experiments I ran to see how MCP really behaves.

## The project

An MCP server holds six fake documents in a Python dict. A client connects to it. A chat program sits on top of the client and lets Claude read and edit the documents.

```mermaid
flowchart LR
    you([you]) -->|"what's in @plan.md?<br/>/format plan.md"| chat[chat.py]
    chat <-->|messages, tool calls| claude[(Claude API)]
    chat --> client[client.py<br/>MCPClient]
    client <-->|"stdio or HTTP"| server[server.py<br/>FastMCP]
    server --> docs[("docs = {<br/>plan.md, report.pdf,<br/>spec.txt, ...}")]
```

The server offers all three things MCP can offer, and the main thing I took from the course is that they differ by **who decides to use them**:

```mermaid
flowchart TB
    subgraph server[DocumentMCP server]
        T["Tools<br/>read_doc_contents<br/>edit_document"]
        R["Resources<br/>docs://documents<br/>docs://documents/{doc_id}"]
        P["Prompts<br/>format"]
    end
    M([the model]) -. decides .-> T
    A([the app]) -. decides .-> R
    U([the user]) -. decides .-> P
```

In the chat program that works out like this: Claude chooses to call `edit_document` on its own. When I type `@plan.md`, my code (not Claude) fetches the resource and pastes it into the message first. When I type `/format plan.md`, I'm picking a prompt the server author wrote.

## Run it

You need Python 3.10 or newer.

```sh
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest -q
```

No API key is needed for anything except the chat. Here's what the rest looks like:

```sh
python examples/demo_no_api_key.py   # tools, resources and prompts in one go
python -m doc_mcp.lab                # guess the reply, then see the real one
python examples/wire_trace.py        # the protocol with the SDK removed
python -m doc_mcp.server --http      # same server over HTTP at :8000/mcp
npx @modelcontextprotocol/inspector python -m doc_mcp.server   # Node 22.19+
python -m doc_mcp                    # chat with Claude, needs .env with your key
```

Or open `index.html` for the same guessing game in the browser, offline:

![The browser replay, showing the resource read after the edit](docs/replay.png)

## The experiment I cared about most

Does a resource see a change made by a tool? I read `plan.md`, changed one word with `edit_document`, then asked for the same document through its resource URI. This is from `python -m doc_mcp.lab`:

```
◆ Change one word
tools/call {"name": "edit_document", "arguments": {"doc_id": "plan.md",
            "old_str": "implementation", "new_str": "delivery"}}
  "text": "The plan outlines the steps for the project's delivery."

◆ Follow the same document
resources/read {"uri": "docs://documents/plan.md"}
  "mimeType": "text/plain",
  "text": "The plan outlines the steps for the project's delivery."
```

Yes. Both handlers use the same dictionary in the running server, so the resource shows the edit. Restart the server and the original sentence comes back, because nothing is saved to disk.

```mermaid
sequenceDiagram
    participant C as client
    participant S as server (docs dict)
    C->>S: tools/call edit_document (implementation → delivery)
    S-->>C: result: "...project's delivery."
    C->>S: resources/read docs://documents/plan.md
    S-->>C: contents: "...project's delivery."
    Note over S: restart the process and it says "implementation" again
```

## Looking under the SDK

The SDK is easy to use, which is also why I never saw what it sends. `examples/wire_trace.py` starts the server as a subprocess and talks to it with hand-written JSON-RPC lines. Here is the part I found most useful, asking for a document that doesn't exist:

```
client -> {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
           "params": {"name": "read_doc_contents", "arguments": {"doc_id": "nope.md"}}}
server -> {"jsonrpc": "2.0", "id": 4, "result": {"content": [{"type": "text",
           "text": "Error executing tool read_doc_contents: Doc with id nope.md not found"}],
           "isError": true}}
```

That's a normal `result`, not an `error`. A tool failing and the protocol failing are two separate things. The full script also shows the opening handshake:

```mermaid
sequenceDiagram
    participant C as client
    participant S as server
    C->>S: initialize (protocol version, my capabilities)
    S-->>C: result (server's capabilities: tools, resources, prompts)
    C--)S: notifications/initialized (no id, no reply)
    C->>S: tools/list
    S-->>C: both tools with their JSON schemas
    C->>S: tools/call
    S-->>C: result
```

## Things that surprised me

**The course's edit tool lies.** If `old_str` isn't in the document, Python's `replace` quietly does nothing and the tool still returns success. Claude would then tell you it edited the file when it hadn't. I made it raise an error instead, so Claude sees the failure and can try again. There's a test for it.

**Two kinds of failure.** Shown above. If your client only checks for a JSON-RPC `error`, it will treat a failed tool call as a success.

**Unknown methods get `-32602`.** The JSON-RPC spec says that should be `-32601`. With the SDK version I used (mcp 1.30) the server answers "Invalid request parameters". Step 8 of `wire_trace.py` shows it.

**Edits don't carry over between clients.** Each stdio client starts its own server process, so each has its own copy of the dict.

**Async fixtures broke my tests.** The stdio transport uses anyio cancel scopes, which have to be entered and exited in the same task. A pytest fixture with teardown raised `RuntimeError`. `tests/helpers.py` has a small decorator that keeps setup and teardown inside the test itself.

**Pin the SDK.** Version 2 renames `FastMCP` to `MCPServer`, so the course code stops importing. `pyproject.toml` pins `mcp[cli]>=1.12,<2`.

## What I added to the course project

- `wire_trace.py` and `tests/test_wire.py`, which talk to the server without the SDK.
- `--http` on the server and `url=` on the client, with a test running the same checks over HTTP. The course says MCP doesn't care about transport, and now I've seen it hold.
- A fake Claude in `tests/test_agent_loop.py`, so the tool-use loop in `chat.py` is tested without an API key. It checks that each tool result goes back with the right `tool_use_id` and that errors are marked `is_error`.
- The fix for the silent edit, plus tool annotations: the reader is marked read-only and the editor destructive.
- The browser replay and `lab.py`, which record real server replies so the page isn't made up.

## Notes

The lesson notes are in [`notes/`](notes/), one per lesson, each ending with a small "at the workbench" task you can try against the replay. There's also a [cheat sheet](docs/cheatsheet.md) and a [one-page architecture note](docs/architecture.md).

Tests run with `pytest -q`: 19 of them, all offline. I ran everything on Python 3.13 with mcp 1.30.

The course project and videos belong to Claude Academy. The notes, experiments and extra code are mine. MIT licensed.
