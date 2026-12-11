# Lesson 6 — Defining Resources

Resources expose **data** — think `GET` handlers. Use them to *fetch* rather than to *act*.

**Motivating feature:** `@doc_name` mentions. The local CLI prints available IDs on startup and resolves recognized mentions before sending the message.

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

## At the workbench

Compare the two resource URIs in exchanges 4 and 5. Removing the filename selects a different handler. It returns an index containing six IDs.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=9g4YpgPCoqg)
