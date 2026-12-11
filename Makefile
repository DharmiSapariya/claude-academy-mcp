.PHONY: install test lab demo wire http inspect chat replay
install:
	pip install -e ".[dev]"
test:
	pytest -q
lab:      ## guided session: predict, then inspect the real replies
	python -m doc_mcp.lab
demo:     ## all three primitives, no API key
	python examples/demo_no_api_key.py
wire:     ## raw JSON-RPC, no SDK
	python examples/wire_trace.py
http:     ## same server over streamable HTTP on :8000/mcp
	python -m doc_mcp.server --http --port 8000
inspect:  ## MCP Inspector (needs Node.js 22.19+)
	npx @modelcontextprotocol/inspector python -m doc_mcp.server
chat:     ## Claude CLI with @mentions and /commands (needs API key)
	python -m doc_mcp
replay:   ## re-record the browser replay from a fresh server
	python -m doc_mcp.lab --capture docs/session.js
