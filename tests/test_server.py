"""End-to-end tests: real MCP client <-> real MCP server over stdio."""

import json

import pytest

from helpers import with_client

pytestmark = pytest.mark.asyncio


@with_client
async def test_lists_both_tools(client):
    names = {t.name for t in await client.list_tools()}
    assert names == {"read_doc_contents", "edit_document"}


@with_client
async def test_tool_schema_is_generated_from_type_hints(client):
    tool = next(t for t in await client.list_tools() if t.name == "edit_document")
    props = tool.inputSchema["properties"]
    assert set(props) == {"doc_id", "old_str", "new_str"}
    assert props["doc_id"]["description"] == "Id of the document that will be edited"


@with_client
async def test_read_tool(client):
    result = await client.call_tool("read_doc_contents", {"doc_id": "plan.md"})
    assert "steps for the project" in result.content[0].text


@with_client
async def test_edit_then_read_persists_state(client):
    await client.call_tool(
        "edit_document",
        {"doc_id": "plan.md", "old_str": "implementation", "new_str": "delivery"},
    )
    result = await client.call_tool("read_doc_contents", {"doc_id": "plan.md"})
    assert "delivery" in result.content[0].text


@with_client
async def test_missing_doc_is_an_error(client):
    result = await client.call_tool("read_doc_contents", {"doc_id": "nope.md"})
    assert result.isError
    assert "not found" in result.content[0].text


@with_client
async def test_direct_resource_returns_parsed_json(client):
    docs = await client.read_resource("docs://documents")
    assert isinstance(docs, list)
    assert "report.pdf" in docs


@with_client
async def test_templated_resource(client):
    text = await client.read_resource("docs://documents/spec.txt")
    assert "technical requirements" in text


@with_client
async def test_prompt_is_listed_and_interpolated(client):
    assert [p.name for p in await client.list_prompts()] == ["format"]
    messages = await client.get_prompt("format", {"doc_id": "plan.md"})
    assert messages[0].role == "user"
    assert "<document_id>\nplan.md\n</document_id>" in messages[0].content.text
