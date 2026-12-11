"""Drive chat.run_turn with a scripted stand-in for Claude. No API key, no network."""

from types import SimpleNamespace as NS

import pytest

from helpers import with_client

from doc_mcp.chat import run_turn

pytestmark = pytest.mark.asyncio


class ScriptedClaude:
    """Mimics ``AsyncAnthropic().messages.create`` and replays canned responses."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []
        self.messages = self

    async def create(self, **kw):
        self.calls.append([dict(m) for m in kw["messages"]])
        return self.responses.pop(0)


def tool_use(name, **args):
    return NS(stop_reason="tool_use",
              content=[NS(type="tool_use", id="toolu_1", name=name, input=args)])


def text(s):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=s)])


@with_client
async def test_loop_runs_the_tool_then_returns_final_text(client):
    llm = ScriptedClaude(tool_use("read_doc_contents", doc_id="plan.md"), text("done"))
    history = [{"role": "user", "content": "what is in plan.md?"}]
    assert await run_turn(llm, "any-model", client, history) == "done"

    # Second request to Claude must carry the tool_result for toolu_1.
    result = llm.calls[1][-1]["content"][0]
    assert result["type"] == "tool_result" and result["tool_use_id"] == "toolu_1"
    assert "steps for the project" in result["content"] and not result["is_error"]


@with_client
async def test_failed_tool_is_reported_to_claude_as_error(client):
    llm = ScriptedClaude(tool_use("edit_document", doc_id="plan.md", old_str="zzz", new_str="y"),
                         text("couldn't"))
    await run_turn(llm, "m", client, [{"role": "user", "content": "x"}])
    result = llm.calls[1][-1]["content"][0]
    assert result["is_error"] is True and "nothing was changed" in result["content"]
