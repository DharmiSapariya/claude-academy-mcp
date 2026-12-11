# Lesson 2 — MCP Clients

The **MCP client** is the bridge between your server and MCP servers: it handles message exchange so your app doesn't touch protocol details.

## Transport agnostic
Client and server can talk over **stdio** (most common — same machine), **HTTP**, **WebSockets**, etc.

## Message types
| Request | Result | Meaning |
|---|---|---|
| `ListToolsRequest` | `ListToolsResult` | "What tools do you have?" |
| `CallToolRequest` | `CallToolResult` | "Run this tool with these args." |

## End-to-end flow ("What repositories do I have?")
```mermaid
sequenceDiagram
    actor U as User
    participant S as Your server
    participant C as MCP client
    participant M as MCP server
    participant L as Claude
    participant G as GitHub
    U->>S: question
    S->>C: list tools
    C->>M: ListToolsRequest
    M-->>C: ListToolsResult
    C-->>S: tools
    S->>L: query + tools
    L-->>S: "call get_repos"
    S->>C: run tool
    C->>M: CallToolRequest
    M->>G: API call
    G-->>M: data
    M-->>C: CallToolResult
    C-->>S: result
    S->>L: tool result
    L-->>S: final answer
    S-->>U: answer
```

→ Code: [`src/doc_mcp/client.py`](../src/doc_mcp/client.py)

## At the workbench

Transport is a constructor argument here: `MCPClient(command=..., args=...)` for stdio, `MCPClient(url="http://127.0.0.1:8000/mcp")` for HTTP. Everything above the session is unchanged (`tests/test_http_transport.py`). To see what the SDK hides, run `python examples/wire_trace.py`.

Compare exchanges 1 and 2. Discovery takes empty parameters. Execution needs both a tool name and a dictionary of arguments. The same open stdio connection handles both.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=itmW3KvJfVw)
