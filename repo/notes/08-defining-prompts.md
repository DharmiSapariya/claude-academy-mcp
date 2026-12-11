# Lesson 8 — Defining Prompts

Prompts are **pre-built, tested instructions** that clients can reuse. A user *can* just type "reformat report.pdf in markdown" — but a server author can spend real time crafting, testing and evaluating a prompt that handles edge cases.

**Example:** `/format doc_id` → clean Markdown with headers, lists, tables.

```python
@mcp.prompt(name="format", description="Rewrites the contents of the document in Markdown format.")
def format_document(doc_id: str = Field(description="Id of the document to format")) -> list[base.Message]:
    return [base.UserMessage(f"...<document_id>{doc_id}</document_id>...")]
```

Return a **list of messages** (user + assistant) → arbitrarily rich conversation starters.

## Benefits
**Consistency · Expertise · Reusability · Maintenance** (fix once, every client improves).

Test in the Inspector: it shows the exact interpolated messages that would go to Claude.

## At the workbench

Read the full format reply. The message supplies a document ID and asks the recipient to edit it. It contains neither the current plan text nor a newly formatted version.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=V-pwpqhw0QU)
