# Lesson 7 — Accessing Resources (client side)

```python
async def read_resource(self, uri: str):
    result = await self.session().read_resource(AnyUrl(uri))
    resource = result.contents[0]
    if isinstance(resource, types.TextResourceContents):
        if resource.mimeType == "application/json":
            return json.loads(resource.text)
    return resource.text
```

- Result has a `contents` list — we take the first element.
- **MIME type decides parsing:** JSON → parsed object, else raw text.

## What the CLI does with it
Type `@` → autocomplete of docs → pick one → contents land **in the prompt** → Claude answers immediately, no extra tool call.

> Resources = **app-controlled** context. Tools = **model-controlled** actions.
