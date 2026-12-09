<div align="center">

<img src="assets/badge.png" alt="Claude Academy — Introduction to Model Context Protocol course completion badge" width="560">

# 🔌 Introduction to Model Context Protocol

**My notes + a working MCP server, client, and Claude-powered CLI — built while completing the [Claude Academy](https://academy.claude.com) course.**

[![CI](https://github.com/DharmiSapariya/claude-academy-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/DharmiSapariya/claude-academy-mcp/actions)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![MCP SDK](https://img.shields.io/badge/mcp-%3C2-informational)
![License](https://img.shields.io/badge/license-MIT-green)

[Verify the badge ✅](https://academy.claude.com/verify/9f30af417c71a4dcd4aff5f9f1cefd39) · Issued December 8, 2026

</div>

---

## ✨ What's inside

| | |
|---|---|
| 📚 **[`notes/`](notes/)** | 9 lesson notes with diagrams, code and takeaways |
| 🛠 **[`src/doc_mcp/server.py`](src/doc_mcp/server.py)** | MCP server exposing **tools + resources + prompts** |
| 🔗 **[`src/doc_mcp/client.py`](src/doc_mcp/client.py)** | `MCPClient` wrapper: tools, resources, prompts, clean teardown |
| 💬 **[`src/doc_mcp/chat.py`](src/doc_mcp/chat.py)** | Claude CLI with an agent loop, `@mentions` and `/commands` |
| ✅ **[`tests/`](tests/)** | End-to-end tests (real client ↔ real server over stdio) |
| 🧾 **[`docs/`](docs/)** | Cheat sheet + architecture diagram |

## 🧠 The one-slide summary

MCP moves tool **definitions and execution** out of your app and into dedicated servers. A server offers three primitives, each controlled by a different party:

| Primitive | Controlled by | In this repo |
|---|---|---|
| 🔧 **Tools** | the **model** | `read_doc_contents`, `edit_document` |
| 📎 **Resources** | the **app** | `@plan.md` → contents injected into the prompt |
| ⚡ **Prompts** | the **user** | `/format plan.md` |

```mermaid
flowchart LR
    U([You]) --> CLI[chat.py]
    CLI <--> LLM[Claude]
    CLI --> MC[MCPClient]
    MC -- stdio --> SRV[FastMCP server]
    SRV --> T[Tools]
    SRV --> R[Resources]
    SRV --> P[Prompts]
```

## 🚀 Quickstart

```bash
git clone https://github.com/DharmiSapariya/claude-academy-mcp.git
cd claude-academy-mcp
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

**1. See all three primitives in action — no API key needed**
```bash
python examples/demo_no_api_key.py
```

**2. Run the tests**
```bash
pytest -q
```

**3. Poke the server in the MCP Inspector** *(needs Node.js 22.19+)*
```bash
npx @modelcontextprotocol/inspector python -m doc_mcp.server
```

**4. Chat with Claude over your MCP server**
```bash
cp .env.example .env        # add your ANTHROPIC_API_KEY
python -m doc_mcp
```
```text
you › What's in @report.pdf?                 # resource injection
you › Change "implementation" to "delivery" in plan.md   # Claude calls edit_document
you › /format plan.md                        # server-authored prompt
```

> ⚠️ Pinned to `mcp[cli]<2`. Version 2 renamed `FastMCP` to `MCPServer`, so the import in `server.py` fails on it.

## 📖 Lesson notes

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

## 🗺 Project layout

```text
claude-academy-mcp/
├── notes/                 # lesson-by-lesson notes
├── docs/                  # cheat sheet + architecture
├── src/doc_mcp/
│   ├── server.py          # tools · resources · prompts
│   ├── client.py          # MCPClient wrapper
│   └── chat.py            # Claude agent loop + CLI
├── tests/                 # pytest, end-to-end over stdio
├── examples/              # no-API-key demo
├── assets/                # badge
└── .github/workflows/     # CI
```

## 🔭 Ideas to extend it

- [ ] Persist documents to disk or SQLite instead of an in-memory dict
- [ ] Add a `create_document` tool and a `summarize` prompt
- [ ] Switch transport from stdio to HTTP
- [ ] Connect the client to a real server (GitHub, filesystem) alongside this one
- [ ] Build a server for one of my own projects

## 🙏 Credits

Course: [Introduction to Model Context Protocol](https://academy.claude.com) by Claude Academy (Anthropic). Notes are written in my own words; the sample server follows the course's starter project.

## 📄 License

[MIT](LICENSE)
