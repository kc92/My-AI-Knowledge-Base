---
id: 16-quick-start-guide
title: Quick Start Guide
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - rag
  - automation
  tech_stack:
  - anthropic
  - python
  - rag
  maturity_level: beginner
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - '```json'
implementation_complexity: low
best_for: []
dependencies: []
related_patterns:
- rag
anti_patterns: []
tags:
- rag
- context
- memory
- workflow
- comprehensive_guide
- vector
- embeddings
- prompt
last_updated: '2025-12-04T20:49:02.173170'
---

# Quick Start Guide

## Prerequisites

- Python 3.11 or higher
- pip package manager

## Installation

### 1. Clone or download the project

```bash
cd "Workflow Development"
```

### 2. Install dependencies

```bash
# Basic installation
pip install -e .

# Full installation with all features
pip install -e ".[all]"

# Or use make
make install-all
```

### 3. Verify installation

```bash
python -m build.cli --version
```

## Basic Build

### Build all formats (JSON, YAML, JSON-LD)

```bash
python -m build.build_all
```

This generates:
- `ai-ready/json/guides/` - 23 JSON files
- `ai-ready/yaml/guides/` - 23 YAML files
- `ai-ready/jsonld/guides/` - 23 JSON-LD files
- `ai-ready/graph/` - Link graph, entities, clusters
- `ai-ready/embeddings/chunks.json` - Semantic chunks
- `ai-ready/search/bm25-index.json` - Search index

### Build with all phases

```bash
python -m build.build_all --all
```

Adds:
- `ai-ready/embeddings/vector-index.faiss` - Vector embeddings
- `ai-ready/graph/knowledge-graph.json` - Full knowledge graph

## Common Commands

### Search documentation

```bash
# Basic search
python -m build.cli search "RAG implementation"

# Search with filters
python -m build.cli search "memory" --category architecture --limit 5
```

### Query a guide

```bash
python -m build.cli query memory-architecture-guide
```

### List entities

```bash
# All entities
python -m build.cli entities

# Technologies only
python -m build.cli entities --type technology
```

### Graph-based query

```bash
python -m build.cli graph-query "embeddings and RAG"
```

### Find related guides

```bash
python -m build.cli graph-related rag-implementation-guide
```

### Generate RAG prompt

```bash
python -m build.cli rag-prompt "How do I implement memory?" --max-tokens 2000
```

## Using with Makefile

```bash
# Install
make install-all

# Build
make build        # Basic build
make build-full   # Full build with all phases

# Query
make search q='RAG implementation'
make query id=memory-architecture-guide
make entities

# Development
make test
make lint
make watch
```

## Using with AI Assistants

### 1. Search first, then ask

```bash
python -m build.cli search "your question"
```

Copy results and paste to AI assistant.

### 2. Get specific guide

```bash
python -m build.cli query guide-id
```

Paste the JSON to provide full context.

### 3. Use graph for complex questions

```bash
python -m build.cli graph-query "complex topic"
```

Paste reasoning paths to AI.

### 4. Generate RAG prompts

```bash
python -m build.cli rag-prompt "your question" --format markdown
```

Use the generated prompt directly.

## MCP Server (Advanced)

### Start the server

```bash
python -m build.mcp_server
```

### Configure Claude Desktop

Add to your MCP configuration:

```json
{
  "mcpServers": {
    "ai-framework-kb": {
      "command": "python",
      "args": ["-m", "build.mcp_server", "--output", "ai-ready"]
    }
  }
}
```

## Troubleshooting

### "Module not found" errors

```bash
pip install -e ".[all]"
```

### "Search index not found"

```bash
python -m build.build_all
```

### "Knowledge graph not found"

```bash
python -m build.cli build-graph
```

### "Vector index not found"

```bash
python -m build.cli build-embeddings --provider mock
```

## Output Locations

| Output | Path |
|--------|------|
| JSON guides | `ai-ready/json/guides/` |
| YAML guides | `ai-ready/yaml/guides/` |
| JSON-LD guides | `ai-ready/jsonld/guides/` |
| Search index | `ai-ready/search/bm25-index.json` |
| Chunks | `ai-ready/embeddings/chunks.json` |
| Vector index | `ai-ready/embeddings/vector-index.faiss` |
| Link graph | `ai-ready/graph/link-graph.json` |
| Entities | `ai-ready/graph/entities.json` |
| Knowledge graph | `ai-ready/graph/knowledge-graph.json` |
| Master index | `ai-ready/json/index.json` |

## Next Steps

1. **Explore the CLI**: `python -m build.cli --help`
2. **Read the module docs**: Check the `notebooklm-upload/` folder
3. **Try different search methods**: keyword, vector, hybrid
4. **Use with AI**: Search, paste results, get specific answers
5. **Set up CI/CD**: Use the GitHub Actions workflows
