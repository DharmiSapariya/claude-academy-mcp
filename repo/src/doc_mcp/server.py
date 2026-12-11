"""Document MCP server — Lessons 3, 6, 8.

Exposes all three MCP primitives over a toy in-memory document store:

* **Tools**     (model-controlled)  -> ``read_doc_contents``, ``edit_document``
* **Resources** (app-controlled)    -> ``docs://documents``, ``docs://documents/{doc_id}``
* **Prompts**   (user-controlled)   -> ``format``

Over HTTP:           python -m doc_mcp.server --http --port 8000
Run the inspector:   mcp dev src/doc_mcp/server.py
Or without uv:       npx @modelcontextprotocol/inspector mcp run src/doc_mcp/server.py

NOTE: pinned to ``mcp[cli]<2``. Version 2 renamed ``FastMCP`` to ``MCPServer``.
"""

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from mcp.types import ToolAnnotations
from pydantic import Field

mcp = FastMCP("DocumentMCP", log_level="ERROR")

# The whole "database": document id -> content, kept in memory.
docs: dict[str, str] = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures",
    "outlook.pdf": "This document presents the projected future performance of the system",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment",
}


def _require(doc_id: str) -> None:
    if doc_id not in docs:
        raise ValueError(f"Doc with id {doc_id} not found")


# --------------------------------------------------------------------------- #
# Tools — Claude decides when to call these                                    #
# --------------------------------------------------------------------------- #
@mcp.tool(
    name="read_doc_contents",
    description="Read the contents of a document and return it as a string.",
    annotations=ToolAnnotations(readOnlyHint=True),
)
def read_document(
    doc_id: str = Field(description="Id of the document to read"),
) -> str:
    _require(doc_id)
    return docs[doc_id]


@mcp.tool(
    name="edit_document",
    description="Edit a document by replacing a string in the documents content with a new string.",
    annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=False),
)
def edit_document(
    doc_id: str = Field(description="Id of the document that will be edited"),
    old_str: str = Field(
        description="The text to replace. Must match exactly, including whitespace."
    ),
    new_str: str = Field(description="The new text to insert in place of the old text."),
) -> str:
    _require(doc_id)
    # The course version silently did nothing when old_str was wrong, so Claude
    # would announce a successful edit that never happened. Fail loudly instead.
    if old_str not in docs[doc_id]:
        raise ValueError(f"old_str not found in {doc_id}; nothing was changed")
    docs[doc_id] = docs[doc_id].replace(old_str, new_str)
    return docs[doc_id]


# --------------------------------------------------------------------------- #
# Resources — the *app* decides when to fetch these (like GET handlers)        #
# --------------------------------------------------------------------------- #
@mcp.resource("docs://documents", mime_type="application/json")
def list_docs() -> list[str]:
    """Direct resource: static URI, no parameters."""
    return list(docs.keys())


@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def fetch_doc(doc_id: str) -> str:
    """Templated resource: ``{doc_id}`` is parsed from the URI and passed in."""
    _require(doc_id)
    return docs[doc_id]


# --------------------------------------------------------------------------- #
# Prompts — the *user* picks these (slash commands)                            #
# --------------------------------------------------------------------------- #
@mcp.prompt(
    name="format",
    description="Rewrites the contents of the document in Markdown format.",
)
def format_document(
    doc_id: str = Field(description="Id of the document to format"),
) -> list[base.Message]:
    prompt = f"""
Your goal is to reformat a document to be written with markdown syntax.

The id of the document you need to reformat is:
<document_id>
{doc_id}
</document_id>

Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
"""
    return [base.UserMessage(prompt)]


def main(argv: list[str] | None = None) -> None:
    """stdio by default; ``--http`` serves the same server over streamable HTTP."""
    import argparse

    ap = argparse.ArgumentParser(description="DocumentMCP server")
    ap.add_argument("--http", action="store_true", help="serve over streamable HTTP, not stdio")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args(argv)
    if args.http:
        mcp.settings.host, mcp.settings.port = args.host, args.port
        mcp.run(transport="streamable-http")  # endpoint: http://HOST:PORT/mcp
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
