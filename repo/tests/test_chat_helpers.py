import pytest

from helpers import with_client

from doc_mcp.chat import inject_mentions, to_anthropic_tools

pytestmark = pytest.mark.asyncio


@with_client
async def test_tools_convert_to_anthropic_shape(client):
    tools = to_anthropic_tools(await client.list_tools())
    assert all({"name", "description", "input_schema"} <= t.keys() for t in tools)


@with_client
async def test_mentions_inject_document_contents(client):
    docs = await client.read_resource("docs://documents")
    out = await inject_mentions(client, "What's in @report.pdf?", docs)
    assert '<document id="report.pdf">' in out
    assert "condenser tower" in out


@with_client
async def test_unknown_mentions_are_left_alone(client):
    docs = await client.read_resource("docs://documents")
    assert await inject_mentions(client, "email me @home", docs) == "email me @home"
