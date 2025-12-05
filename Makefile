# AI Framework Builder Makefile
# ================================

.PHONY: help install install-all build build-full clean test lint watch \
        search query entities graph mcp-server validate

# Default target
help:
	@echo "AI Framework Builder"
	@echo "===================="
	@echo ""
	@echo "Setup:"
	@echo "  make install      Install base dependencies"
	@echo "  make install-all  Install all dependencies (including embeddings, graph, MCP)"
	@echo ""
	@echo "Build:"
	@echo "  make build        Build Phase 1-2 (JSON, YAML, JSON-LD, search)"
	@echo "  make build-full   Build all phases (includes embeddings and graph)"
	@echo "  make clean        Remove generated files"
	@echo ""
	@echo "Development:"
	@echo "  make test         Run tests"
	@echo "  make lint         Run linter"
	@echo "  make watch        Watch for changes and rebuild"
	@echo "  make validate     Validate generated outputs"
	@echo ""
	@echo "Query:"
	@echo "  make search q='your query'   Search documentation"
	@echo "  make query id=guide-id       Query a specific guide"
	@echo "  make entities                List entities"
	@echo "  make graph q='query'         Graph-based query"
	@echo ""
	@echo "Server:"
	@echo "  make mcp-server   Start MCP server"

# Setup
install:
	pip install -e ".[dev]"

install-all:
	pip install -e ".[all]"

# Build targets
build:
	python -m build.build_all

build-full:
	python -m build.build_all --all --provider mock

clean:
	rm -rf ai-ready/
	rm -rf build/__pycache__/
	rm -rf build/src/__pycache__/
	rm -rf .pytest_cache/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

# Development
test:
	pytest tests/ -v --tb=short

lint:
	ruff check build/
	mypy build/src/

watch:
	python -m build.cli watch

validate:
	python -m build.cli validate

# Query commands
search:
ifndef q
	@echo "Usage: make search q='your query'"
else
	python -m build.cli search "$(q)"
endif

query:
ifndef id
	@echo "Usage: make query id=guide-id"
else
	python -m build.cli query $(id)
endif

entities:
	python -m build.cli entities --limit 30

graph:
ifndef q
	@echo "Usage: make graph q='your query'"
else
	python -m build.cli graph-query "$(q)"
endif

# Server
mcp-server:
	python -m build.mcp_server

# Stats
stats:
	python -m build.cli stats
