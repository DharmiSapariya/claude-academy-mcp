.PHONY: install test inspect chat
install:
	pip install -e ".[dev]"
test:
	pytest -q
inspect:  ## open the MCP Inspector (needs Node.js 22.19+)
	npx @modelcontextprotocol/inspector python -m doc_mcp.server
chat:
	python -m doc_mcp
