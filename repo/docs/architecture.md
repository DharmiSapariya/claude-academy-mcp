# Architecture

```mermaid
flowchart TB
    U([You]) -->|"text · @mention · /command"| CLI[chat.py<br/>agent loop]
    CLI -->|messages + tools| LLM[Claude API]
    LLM -->|tool_use| CLI
    CLI --> MC[client.py<br/>MCPClient]
    MC -- "stdio" --> SRV[server.py<br/>FastMCP]
    SRV --> T[Tools<br/>read_doc_contents<br/>edit_document]
    SRV --> R[Resources<br/>docs://documents<br/>docs://documents/id]
    SRV --> P[Prompts<br/>format]
    T & R & P --> DB[(in-memory docs dict)]
```

## Where each primitive enters the loop
1. **Resource** — `inject_mentions()` resolves `@doc` *before* calling Claude.
2. **Prompt** — `/format doc` is fetched with `get_prompt()` and becomes the user message.
3. **Tool** — `run_turn()` loops while `stop_reason == "tool_use"`, executing each call via `MCPClient.call_tool()`.
