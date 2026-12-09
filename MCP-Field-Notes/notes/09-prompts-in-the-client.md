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
Enter `/format plan.md`. The CLI looks up the named prompt, supplies the document ID, and appends the returned messages to the conversation.

Claude receives the instructions + doc id, then uses **tools** to fetch and edit the doc.

## The punchline: three primitives, three controllers
| Primitive | Who decides to use it | Example |
|---|---|---|
| **Tool** | the **model** | `edit_document` |
| **Resource** | the **app** | `@plan.md` injection |
| **Prompt** | the **user** | `/format plan.md` |

## At the workbench

In free play, call prompts/get twice with different doc_id values. Compare the document_id block in each message. The template stays on the server while each invocation supplies its own argument.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=xGGOoDNMVwo)
