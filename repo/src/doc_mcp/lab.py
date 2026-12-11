"""Run the field notebook against a fresh local MCP server."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from .client import MCPClient


# Each question precedes its request so readers can predict the result.
STOPS = [
    ("Find the switches", "tools/list", {}, "Which tool can change a document?",
     ["read_doc_contents", "edit_document"], 1,
     "The tool list carries names, descriptions and input schemas. Look for old_str and new_str in the editor's schema."),
    ("Open the plan", "tools/call", {"name": "read_doc_contents", "arguments": {"doc_id": "plan.md"}},
     "What does the reader need?", ["A document ID", "An absolute file path"], 0,
     "plan.md is a key in the server's in-memory dictionary. Its filename suffix is just part of the key."),
    ("Change one word", "tools/call", {"name": "edit_document", "arguments": {"doc_id": "plan.md", "old_str": "implementation", "new_str": "delivery"}},
     "Where will the edit live?", ["In a file beside the server", "In this server process"], 1,
     "Both handlers use the same dictionary. Keep the session open for the next read. A fresh server starts with the original plan."),
    ("Follow the same document", "resources/read", {"uri": "docs://documents/plan.md"},
     "Which word will the resource return?", ["implementation", "delivery"], 1,
     "The URI selects the same entry the tool just edited. Check the MIME type alongside the text."),
    ("Browse the shelf", "resources/read", {"uri": "docs://documents"},
     "What does the shelf contain?", ["Document IDs", "Every document's full text"], 0,
     "The direct URI returns a JSON index. The client wrapper decodes that text into a list before the CLI resolves an @mention."),
    ("Unfold a slash command", "prompts/get", {"name": "format", "arguments": {"doc_id": "plan.md"}},
     "What comes back from the prompt?", ["A formatted plan", "Instructions containing the plan ID"], 1,
     "The prompt returns a message. The Claude CLI can pass it to a model, which can then request tools. Fetching it alone leaves the plan as it was."),
    ("Ask for a missing page", "tools/call", {"name": "read_doc_contents", "arguments": {"doc_id": "missing.md"}},
     "How does the client recognize this failure?", ["An empty document", "The tool result sets isError"], 1,
     "The server reports the missing ID in a tool result. You can make another request in the same session."),
]


async def dispatch(session, method, params):
    handlers = {
        "tools/list": session.list_tools,
        "tools/call": session.call_tool,
        "resources/read": session.read_resource,
        "prompts/get": session.get_prompt,
        "prompts/list": session.list_prompts,
    }
    result = await handlers[method](**params)
    return result.model_dump(mode="json", by_alias=True, exclude_none=True)


async def run(capture):
    records = []
    async with MCPClient(sys.executable, ["-m", "doc_mcp.server"]) as client:
        for title, method, params, question, choices, answer, note in STOPS:
            if capture is None:
                print(f"\n◆ {title}\n{question}")
                for index, choice in enumerate(choices, 1):
                    print(f"  {index}. {choice}")
                guess = input("Predict 1 or 2, or press Enter to inspect › ").strip()
                if guess in ("1", "2"):
                    print("Correct." if int(guess) == answer + 1 else f"Answer — {choices[answer]}")
            result = await dispatch(client.session(), method, params)
            record = dict(title=title, method=method, params=params, question=question,
                          choices=choices, answer=answer, note=note, result=result)
            records.append(record)
            if capture is None:
                print(method, json.dumps(params), "\n", json.dumps(result, indent=2), "\n", note)
        if capture is None:
            print("\nFree play • choose a method, then supply JSON parameters. Enter to finish.")
            methods = ["tools/list", "tools/call", "resources/read", "prompts/list", "prompts/get"]
            print("  ".join(methods))
            while method := input("Method › ").strip():
                if method not in methods:
                    print("Choose a method shown above.")
                    continue
                try:
                    params = json.loads(input("Parameters [{}] › ") or "{}")
                    result = await dispatch(client.session(), method, params)
                    print(json.dumps(result, indent=2))
                except Exception as error:
                    print(f"Request failed — {error}")
    if capture is not None:
        capture.write_text("const sessionLog = " + json.dumps(records, indent=2) + ";\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path, help="write the browser replay data file")
    try:
        asyncio.run(run(parser.parse_args().capture))
    except (EOFError, KeyboardInterrupt):
        pass
