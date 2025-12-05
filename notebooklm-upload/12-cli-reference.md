---
id: 12-cli-reference
title: CLI Reference (build/cli.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  tech_stack:
  - openai
  - python
  - rag
  maturity_level: beginner
  use_cases:
  - '**'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - file
implementation_complexity: low
best_for:
- '**'
dependencies: []
related_patterns:
- OPTIONS
- 'default: ai-ready'
- rag
anti_patterns: []
tags:
- rag
- context
- memory
- comprehensive_guide
- vector
- agent
- embeddings
- prompt
last_updated: '2025-12-04T20:49:02.105697'
---

# CLI Reference (build/cli.py)

## Overview

The CLI provides commands for building, searching, and querying the documentation knowledge base.

```bash
# General usage
python -m build.cli [COMMAND] [OPTIONS]

# Or if installed
ai-build [COMMAND] [OPTIONS]
```

## Build Commands

### build

Build AI-readable outputs from markdown documentation.

```bash
python -m build.cli build [OPTIONS]

Options:
  -s, --source PATH    Source directory containing markdown files [default: .]
  -o, --output PATH    Output directory for generated files [default: ai-ready]
  -f, --format FORMAT  Output formats (json, yaml, jsonld, all) [default: all]
  -c, --config PATH    Path to build configuration file
  -v, --verbose        Verbose output
```

**Examples:**
```bash
# Basic build
python -m build.cli build

# Build to custom directory
python -m build.cli build --output my-output

# Build only JSON format
python -m build.cli build --format json

# Verbose output
python -m build.cli build --verbose
```

### build-embeddings

Build vector embeddings index from chunks.

```bash
python -m build.cli build-embeddings [OPTIONS]

Options:
  -o, --output PATH      Output directory [default: ai-ready]
  -p, --provider CHOICE  Embedding provider (openai, local, mock) [default: mock]
  -m, --model TEXT       Model name for embeddings
```

**Examples:**
```bash
# Build with mock provider (for testing)
python -m build.cli build-embeddings --provider mock

# Build with local model
python -m build.cli build-embeddings --provider local

# Build with OpenAI
python -m build.cli build-embeddings --provider openai
```

### build-graph

Build knowledge graph from guides.

```bash
python -m build.cli build-graph [OPTIONS]

Options:
  -o, --output PATH    Output directory [default: ai-ready]
```

**Example:**
```bash
python -m build.cli build-graph
```

## Search Commands

### search

Search the documentation knowledge base.

```bash
python -m build.cli search QUERY [OPTIONS]

Options:
  -i, --index PATH       Path to search index [default: ai-ready/search/bm25-index.json]
  -l, --limit INTEGER    Maximum results [default: 10]
  -c, --category TEXT    Filter by category
  -d, --difficulty TEXT  Filter by difficulty
```

**Examples:**
```bash
# Basic search
python -m build.cli search "RAG implementation"

# Search with limit
python -m build.cli search "memory" --limit 5

# Search with category filter
python -m build.cli search "embeddings" --category architecture

# Search with difficulty filter
python -m build.cli search "agents" --difficulty advanced
```

### rag-search

Perform RAG-style retrieval search.

```bash
python -m build.cli rag-search QUERY [OPTIONS]

Options:
  -o, --output PATH      Output directory [default: ai-ready]
  -m, --method CHOICE    Search method (vector, keyword, hybrid) [default: keyword]
  -l, --limit INTEGER    Maximum results [default: 5]
  -p, --provider CHOICE  Embedding provider (openai, local, mock) [default: mock]
```

**Examples:**
```bash
# Keyword search
python -m build.cli rag-search "how to implement embeddings" --method keyword

# Hybrid search
python -m build.cli rag-search "RAG patterns" --method hybrid

# Vector search with local embeddings
python -m build.cli rag-search "memory architecture" --method vector --provider local
```

### rag-prompt

Generate a RAG prompt with retrieved context.

```bash
python -m build.cli rag-prompt QUERY [OPTIONS]

Options:
  -o, --output PATH       Output directory [default: ai-ready]
  --max-tokens INTEGER    Maximum context tokens [default: 4000]
  -f, --format CHOICE     Context format (markdown, xml, json) [default: markdown]
```

**Examples:**
```bash
# Generate markdown prompt
python -m build.cli rag-prompt "explain memory architecture" --format markdown

# Generate with token limit
python -m build.cli rag-prompt "RAG best practices" --max-tokens 2000

# Generate XML format
python -m build.cli rag-prompt "agent patterns" --format xml
```

## Query Commands

### query

Query a specific guide's data.

```bash
python -m build.cli query GUIDE_ID [OPTIONS]

Options:
  -o, --output PATH    Output directory [default: ai-ready]
  -f, --format CHOICE  Format (json, yaml) [default: json]
```

**Examples:**
```bash
# Query a guide
python -m build.cli query memory-architecture-guide

# Query in YAML format
python -m build.cli query rag-implementation-guide --format yaml
```

### related

Find guides related to a specific guide (using link graph).

```bash
python -m build.cli related GUIDE_ID [OPTIONS]

Options:
  -o, --output PATH    Output directory [default: ai-ready]
```

**Example:**
```bash
python -m build.cli related memory-architecture-guide
```

### entities

List extracted entities (technologies, concepts, patterns).

```bash
python -m build.cli entities [OPTIONS]

Options:
  -o, --output PATH    Output directory [default: ai-ready]
  -t, --type TEXT      Filter by entity type (technology, concept, pattern)
  -l, --limit INTEGER  Maximum results [default: 20]
```

**Examples:**
```bash
# List all entities
python -m build.cli entities

# List technologies
python -m build.cli entities --type technology

# List top 30 concepts
python -m build.cli entities --type concept --limit 30
```

## Graph Commands

### graph-query

Perform multi-hop graph reasoning query.

```bash
python -m build.cli graph-query QUERY [OPTIONS]

Options:
  -o, --output PATH      Output directory [default: ai-ready]
  --max-hops INTEGER     Maximum reasoning hops [default: 2]
```

**Examples:**
```bash
# Basic graph query
python -m build.cli graph-query "RAG with embeddings"

# Query with more hops
python -m build.cli graph-query "memory and vector stores" --max-hops 3
```

### graph-related

Find guides related to a given guide using the knowledge graph.

```bash
python -m build.cli graph-related GUIDE_ID [OPTIONS]

Options:
  -o, --output PATH    Output directory [default: ai-ready]
  -l, --limit INTEGER  Maximum results [default: 5]
```

**Example:**
```bash
python -m build.cli graph-related memory-architecture-guide --limit 10
```

## Utility Commands

### stats

Show statistics about the documentation.

```bash
python -m build.cli stats [OPTIONS]

Options:
  -s, --source PATH    Source directory [default: .]
```

**Example:**
```bash
python -m build.cli stats
```

### validate

Validate generated outputs against schemas.

```bash
python -m build.cli validate [OPTIONS]

Options:
  -o, --output PATH    Output directory to validate [default: ai-ready]
  --schemas PATH       Directory containing JSON schemas [default: build/schemas]
```

**Example:**
```bash
python -m build.cli validate
```

### watch

Watch for changes and rebuild automatically.

```bash
python -m build.cli watch [OPTIONS]

Options:
  -s, --source PATH    Source directory to watch [default: .]
  -o, --output PATH    Output directory [default: ai-ready]
```

**Example:**
```bash
python -m build.cli watch
```

## Quick Reference

| Command | Description |
|---------|-------------|
| `build` | Build JSON/YAML/JSON-LD outputs |
| `build-embeddings` | Build vector embeddings index |
| `build-graph` | Build knowledge graph |
| `search` | BM25 full-text search |
| `rag-search` | RAG-style retrieval search |
| `rag-prompt` | Generate RAG prompt with context |
| `query` | Query specific guide data |
| `related` | Find related guides (link-based) |
| `entities` | List extracted entities |
| `graph-query` | Multi-hop graph reasoning |
| `graph-related` | Find related guides (graph-based) |
| `stats` | Show documentation statistics |
| `validate` | Validate outputs against schemas |
| `watch` | Watch and rebuild on changes |
