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
Enter `What is in @plan.md?`. The CLI reads the resource and includes its contents in the message it sends to Claude.

> Resources = **app-controlled** context. Tools = **model-controlled** actions.

## At the workbench

Inspect the shelf reply. The MCP response contains a text field holding JSON. The application decodes that field once, then uses the resulting list to recognize document mentions.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=Xm3ipTtm6KI)
