# Lesson 6 — Defining Resources

Resources expose **data** — think `GET` handlers. Use them to *fetch* rather than to *act*.

**Motivating feature:** `@doc_name` mentions. Typing `@` shows an autocomplete list; a mentioned doc's contents are injected straight into the prompt, so Claude needn't spend a tool call to fetch it.

Request/response: `ReadResourceRequest(uri)` → `ReadResourceResult`.

## Two kinds
| | Direct | Templated |
|---|---|---|
| URI | static (`docs://documents`) | has params (`docs://documents/{doc_id}`) |
| Params | none | SDK parses & passes as kwargs |

```python
@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]: ...

@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str: ...
```

`mime_type` is a hint to clients: `application/json`, `text/plain`, `application/pdf`, …
The SDK serializes return values for you.

In the Inspector: **Resources** tab → *URIs* (direct) and *Templates* (templated).
