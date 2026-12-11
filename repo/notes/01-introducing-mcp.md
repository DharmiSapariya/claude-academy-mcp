# Lesson 1 — Introducing MCP

**Core idea:** MCP is a communication layer that hands Claude context and tools *without* you hand-writing the integration code.

## The problem
A chat app lets users ask *"What open PRs do I have across all my repos?"* Claude needs GitHub tools. GitHub is huge (repos, PRs, issues, projects…), so doing it yourself means writing, testing and maintaining a mountain of tool schemas + functions.

## The fix
Move tool **definitions and execution** off your server and into an **MCP server**:

```mermaid
flowchart LR
    A[Your server<br/>+ MCP client] <--> B[GitHub MCP server<br/>tools · prompts · resources]
    B --> C[(GitHub API)]
    A <--> D[Claude]
```

## FAQ
| Question | Answer |
|---|---|
| Who writes MCP servers? | Anyone. Often the service provider ships an official one (e.g. AWS). |
| How is it different from calling the API directly? | Schemas + functions are already written for you. |
| Is MCP the same as tool use? | **No.** Tool use = *how Claude calls tools*. MCP = *who provides the tools*. Complementary. |

## Takeaway
MCP trades "maintain N integrations" for "connect to servers someone else maintains."

## At the workbench

Trace the first exchange in the replay. The server supplies both tool schemas. The lab can discover them before anyone has submitted a question to Claude.

[Open the session replay](../index.html) · [Course video](https://www.youtube.com/watch?v=36b3CsWvcIw)
