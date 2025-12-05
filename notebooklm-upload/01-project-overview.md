---
id: 01-project-overview
title: AI Framework Builder - Project Overview
category: tool_specific
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  tech_stack:
  - pydantic
  - python
  - rag
  maturity_level: intermediate
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: medium
best_for: []
dependencies: []
related_patterns:
- rag
anti_patterns: []
tags:
- rag
- context
- workflow
- vector
- tool_specific
- agent
- embeddings
- prompt
last_updated: '2025-12-04T20:49:01.948347'
---

# AI Framework Builder - Project Overview

## What Is This Project?

The AI Framework Builder is an enterprise-grade documentation transformation system that converts human-readable markdown documentation into AI-optimized formats. It transforms 23 markdown guides (76,759+ words) about AI agent development into a fully queryable, searchable knowledge base.

## Core Purpose

Transform documentation from passive text files into an active knowledge base that AI agents can:

1. **Search** - Find exactly what's relevant using BM25 full-text search
2. **Navigate** - Follow relationships between concepts via knowledge graph
3. **Retrieve** - Get precisely-sized chunks optimized for RAG
4. **Reason** - Use graph structure for multi-hop inference
5. **Integrate** - Connect via MCP (Model Context Protocol) for seamless tool access

## The Problem It Solves

When working with AI assistants on large documentation sets, several issues arise:

| Problem | Impact |
|---------|--------|
| Context window limits | Can't fit 76K+ words in a single prompt |
| No structure | AI parses markdown on-the-fly, missing relationships |
| No relevance filtering | Everything seems equally important |
| No cross-references | AI doesn't know Guide A relates to Guide B |
| Repeated re-parsing | Every conversation starts from scratch |

## The Solution

The system pre-processes documentation into structured formats:

- **JSON/YAML/JSON-LD** - Structured data with metadata, sections, code examples
- **Semantic Chunks** - 400-800 token pieces optimized for RAG retrieval
- **BM25 Search Index** - Full-text search with relevance scoring
- **Knowledge Graph** - 1,697 nodes and 1,910 edges showing concept relationships
- **Entity Index** - 146 extracted entities (technologies, concepts, patterns)
- **MCP Server** - Standardized AI access via Model Context Protocol

## Build Phases

The system is built in 6 phases:

1. **Phase 1: Core Infrastructure** - Parsing and multi-format transformation
2. **Phase 2: Cross-references & Search** - Link resolution, entities, BM25 index
3. **Phase 3: RAG Integration** - Embeddings, vector index, hybrid search
4. **Phase 4: GraphRAG** - Knowledge graph with multi-hop reasoning
5. **Phase 5: MCP Server** - Standardized AI tool access
6. **Phase 6: CI/CD Automation** - GitHub Actions workflows

## Key Statistics

| Metric | Value |
|--------|-------|
| Source Guides | 23 markdown files |
| Total Words | 76,759+ |
| JSON Outputs | 23 files |
| YAML Outputs | 23 files |
| JSON-LD Outputs | 23 files |
| Semantic Chunks | 106 |
| Total Tokens | 28,589 |
| BM25 Documents | 696 |
| BM25 Terms | 4,640 |
| Graph Nodes | 1,697 |
| Graph Edges | 1,910 |
| Entities | 146 |

## Technology Stack

- **Python 3.11+** - Core language
- **mistune v3** - Markdown parsing (AST-based)
- **Pydantic** - Data validation
- **FAISS** - Vector similarity search
- **Click + Rich** - CLI interface
- **MCP SDK** - Model Context Protocol server
