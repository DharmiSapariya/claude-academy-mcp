# Lesson 9 — Prompts in the Client

```python
async def list_prompts(self):
    result = await self.session().list_prompts()
    return result.prompts

async def get_prompt(self, prompt_name, args: dict[str, str]):
    result = await self.session().get_prompt(prompt_name, args)
    return result.messages
```

`args` → keyword args of the server's prompt function. E.g. `{"doc_id": "plan.md"}` fills `doc_id`.

## In the CLI
Type `/` → commands appear → highlight `format` → press **Space** (not Enter) to list docs → pick one → Enter. *(Enter before choosing a doc crashes the sample app.)*

Claude receives the instructions + doc id, then uses **tools** to fetch and edit the doc.

## The punchline: three primitives, three controllers
| Primitive | Who decides to use it | Example |
|---|---|---|
| **Tool** | the **model** | `edit_document` |
| **Resource** | the **app** | `@plan.md` injection |
| **Prompt** | the **user** | `/format plan.md` |
