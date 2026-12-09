# Lesson 4 — The Server Inspector

Test a server **without** wiring it into a full app.

```bash
mcp dev src/doc_mcp/server.py                                  # needs uv
npx @modelcontextprotocol/inspector python -m doc_mcp.server   # without uv
```

Needs **Node.js 22.19+**. Prints a local URL (`http://127.0.0.1:6274…`).

## Workflow
1. Flip the switch on the server card → *Disconnected* ➜ *Connected*
2. Tabs appear: **Tools · Prompts · Resources**
3. Pick a tool, fill the inputs, run it, check status + output
4. Chain calls — **state persists** between calls (edit → read to confirm)

Use it to iterate fast, hit edge cases (missing doc id!), and debug live.

## At the workbench

Try the missing-document request from exchange 7, then read plan.md in the same session. A tool failure produces an error result and the connection stays usable.

[Open the session replay](../index.html)
