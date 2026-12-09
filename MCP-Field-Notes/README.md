# MCP Field Notes

**Can a resource see a change made by a tool?** Follow one word through Dharmi’s document server. Read `plan.md`, change *implementation* to *delivery*, then ask for the same document by URI.

## Play the recorded session

Open **[index.html](index.html)** from the extracted folder in a browser. Seven short predictions let you inspect the actual SDK responses from a single local stdio session. The replay works offline. On GitHub, the HTML link displays the source.

<details>
<summary>Peek at the experiment’s result</summary>

The tool initially read “The plan outlines the steps for the project's implementation.” After the edit, the resource returned “The plan outlines the steps for the project's delivery.” Both handlers read from the same dictionary in the running server. Restarting the server restores the seed documents.

</details>

## Take the controls

From the extracted project folder, with Python 3.10 or later installed:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m doc_mcp.lab
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The lab starts its own server and needs no API key. After the guided calls, **free play** keeps that server alive. Enter `resources/read` at the method prompt and `{"uri":"docs://documents/plan.md"}` at the parameters prompt. Can you change *delivery* to *launch* with `tools/call` and prove the edit with a second resource read?

To refresh the browser replay from a fresh server session:

```sh
python -m doc_mcp.lab --capture docs/session.js
```

## Read the nine lessons

| # | Lesson | Key idea |
|---|---|---|
| 1 | [Introducing MCP](notes/01-introducing-mcp.md) | Shift tool authoring to MCP servers |
| 2 | [MCP clients](notes/02-mcp-clients.md) | Transport-agnostic bridge; List/Call messages |
| 3 | [Building the server](notes/03-building-the-server.md) | Decorators replace hand-written JSON schemas |
| 4 | [The inspector](notes/04-the-inspector.md) | Test servers without a full app |
| 5 | [Implementing a client](notes/05-implementing-a-client.md) | `list_tools()` + `call_tool()` |
| 6 | [Defining resources](notes/06-defining-resources.md) | Direct vs templated URIs |
| 7 | [Accessing resources](notes/07-accessing-resources.md) | MIME-type-aware `read_resource()` |
| 8 | [Defining prompts](notes/08-defining-prompts.md) | Expert, tested prompts as reusable commands |
| 9 | [Prompts in the client](notes/09-prompts-in-the-client.md) | `list_prompts()` + `get_prompt()` |

## Explore the implementation

- [Server](src/doc_mcp/server.py) — two tools, a document index, a resource template and a reusable prompt.
- [Client](src/doc_mcp/client.py) — starts the connection, initializes the session and decodes resource results.
- [Claude CLI](src/doc_mcp/chat.py) — resolves `@plan.md`, expands `/format plan.md` and handles model-requested tool calls. To run it, copy `.env.example` to `.env`, set your Anthropic API key and an available model ID, then run `python -m doc_mcp`.
- [Architecture](docs/architecture.md) · [Cheat sheet](docs/cheatsheet.md) · [Tests](tests/) — run `python -m pytest -q` to check the client and server.

## Course record

Adapted from the supplied Claude Academy lesson notes and document-server project. Dharmi’s course badge was issued December 8, 2026. [View badge](assets/badge.pdf) · [Verify credential](https://academy.claude.com/verify/9f30af417c71a4dcd4aff5f9f1cefd39) · [Project license](LICENSE)
