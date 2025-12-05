---
id: 15-architecture-diagram
title: System Architecture
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - rag
  - automation
  tech_stack:
  - openai
  - anthropic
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
- tools
- context
- memory
- comprehensive_guide
- vector
- embeddings
- prompt
last_updated: '2025-12-04T20:49:02.161054'
---

# System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Markdown Source Files                         │
│                      (23 guides, 76K+ words)                     │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 1                                  │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │   Parser    │───▶│ Transformer  │───▶│  JSON/YAML/LD   │    │
│  │ (mistune v3)│    │ (multi-fmt)  │    │    Outputs      │    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 2                                  │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │   Linker    │    │   Chunker    │    │     Search      │    │
│  │(refs/entity)│    │ (semantic)   │    │    (BM25)       │    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 3                                  │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    │
│  │ Embeddings  │    │ VectorIndex  │    │   Retriever     │    │
│  │(OpenAI/local│───▶│   (FAISS)    │───▶│  (RAG pipeline) │    │
│  └─────────────┘    └──────────────┘    └─────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 4                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Knowledge Graph (GraphRAG)                  │   │
│  │   • 1,697 nodes (guides, sections, concepts, tech)      │   │
│  │   • 1,910 edges (contains, references, related_to)      │   │
│  │   • Multi-hop reasoning queries                          │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 5                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    MCP Server                            │   │
│  │   Tools: search_docs, get_guide, graph_query, etc.      │   │
│  │   Resources: kb://guides/*, kb://entities               │   │
│  │   Prompts: rag_prompt, concept_explanation              │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PHASE 6                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                  CI/CD Automation                        │   │
│  │   • GitHub Actions (build, validate-pr, scheduled)      │   │
│  │   • Makefile for local development                       │   │
│  │   • Artifact deployment & releases                       │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Markdown   │────▶│    Parser    │────▶│  ParsedDoc   │
│    Files     │     │              │     │   (AST)      │
└──────────────┘     └──────────────┘     └──────────────┘
                                                  │
                     ┌────────────────────────────┼────────────────────────────┐
                     │                            │                            │
                     ▼                            ▼                            ▼
              ┌──────────────┐            ┌──────────────┐            ┌──────────────┐
              │     JSON     │            │     YAML     │            │   JSON-LD    │
              │ Transformer  │            │ Transformer  │            │ Transformer  │
              └──────────────┘            └──────────────┘            └──────────────┘
                     │                            │                            │
                     ▼                            ▼                            ▼
              ┌──────────────┐            ┌──────────────┐            ┌──────────────┐
              │  .json files │            │  .yaml files │            │.jsonld files │
              └──────────────┘            └──────────────┘            └──────────────┘
```

## Search Architecture

```
┌──────────────┐
│    Query     │
└──────────────┘
        │
        ▼
┌───────────────────────────────────────────────────────────────┐
│                      Hybrid Searcher                           │
│  ┌─────────────────┐              ┌─────────────────┐        │
│  │   BM25 Search   │              │  Vector Search  │        │
│  │   (keyword)     │              │  (semantic)     │        │
│  └────────┬────────┘              └────────┬────────┘        │
│           │                                 │                  │
│           │    ┌───────────────────┐       │                  │
│           └───▶│ Reciprocal Rank   │◀──────┘                  │
│                │     Fusion        │                          │
│                └─────────┬─────────┘                          │
└───────────────────────────┼───────────────────────────────────┘
                            │
                            ▼
                   ┌──────────────┐
                   │   Results    │
                   │  (ranked)    │
                   └──────────────┘
```

## Knowledge Graph Structure

```
                         ┌─────────────────┐
                         │   Guide Node    │
                         │    (GUIDE)      │
                         └────────┬────────┘
                                  │ CONTAINS
               ┌──────────────────┼──────────────────┐
               ▼                  ▼                  ▼
         ┌──────────┐      ┌──────────┐      ┌──────────┐
         │ Section  │      │ Section  │      │  Code    │
         │(SECTION) │      │(SECTION) │      │(CODE_EX) │
         └──────────┘      └──────────┘      └──────────┘

                         ┌─────────────────┐
                         │   Guide Node    │──── USES ────▶ Technology
                         └────────┬────────┘
                                  │ REFERENCES
                                  ▼
                         ┌─────────────────┐
                         │  Concept Node   │──RELATED_TO──▶ Other Concept
                         │   (CONCEPT)     │
                         └─────────────────┘
```

## RAG Retrieval Flow

```
┌──────────────┐
│  User Query  │
└──────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────────────┐
│                        RAG Retriever                          │
│                                                               │
│  ┌────────────────┐    ┌────────────────┐                   │
│  │ Search Index   │    │ Vector Index   │                   │
│  │    (BM25)      │    │   (FAISS)      │                   │
│  └───────┬────────┘    └───────┬────────┘                   │
│          │                      │                            │
│          └──────────┬───────────┘                            │
│                     ▼                                        │
│          ┌────────────────────┐                              │
│          │  Context Assembler │                              │
│          │  - Deduplication   │                              │
│          │  - Token budgeting │                              │
│          │  - Formatting      │                              │
│          └─────────┬──────────┘                              │
└────────────────────┼─────────────────────────────────────────┘
                     │
                     ▼
            ┌──────────────┐
            │  RAG Prompt  │
            │  - System    │
            │  - Context   │
            │  - Query     │
            └──────────────┘
```

## MCP Server Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      MCP Server                              │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                       Tools                           │  │
│  │  search_docs | get_guide | list_guides | get_entities │  │
│  │  graph_query | get_related                            │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                     Resources                         │  │
│  │  kb://index | kb://entities | kb://guides/{id}        │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                      Prompts                          │  │
│  │  rag_prompt | concept_explanation                     │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                  Data Loaders                         │  │
│  │  BM25Index | VectorIndex | KnowledgeGraph | Guides   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ stdio
                            ▼
                   ┌──────────────┐
                   │  AI Client   │
                   │(Claude, etc.)│
                   └──────────────┘
```

## Output Structure

```
ai-ready/
├── json/
│   ├── guides/           # 23 JSON files
│   │   ├── memory-architecture-guide.json
│   │   ├── rag-implementation-guide.json
│   │   └── ...
│   ├── collections/
│   │   └── all-code-examples.json
│   └── index.json        # Master index
│
├── yaml/
│   ├── guides/           # 23 YAML files
│   └── index.yaml
│
├── jsonld/
│   └── guides/           # 23 JSON-LD files
│
├── graph/
│   ├── link-graph.json       # Cross-references
│   ├── entities.json         # Extracted entities
│   ├── topic-clusters.json   # Topic clustering
│   └── knowledge-graph.json  # Full knowledge graph
│
├── embeddings/
│   ├── chunks.json           # Semantic chunks
│   ├── cache/                # Embedding cache
│   ├── vector-index.faiss    # FAISS index
│   └── vector-index.json     # Index metadata
│
└── search/
    └── bm25-index.json       # BM25 search index
```

## Module Dependencies

```
parser.py
    │
    ▼
transformer.py
    │
    ├──▶ linker.py ──▶ graph.py
    │
    ├──▶ chunker.py ──▶ embeddings.py ──▶ retriever.py
    │
    └──▶ search.py ──────────────────────────┘
                                              │
                                              ▼
                                        mcp_server.py
```
