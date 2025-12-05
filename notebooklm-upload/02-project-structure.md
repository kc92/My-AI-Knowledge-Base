---
id: 02-project-structure
title: AI Framework Builder - Project Structure
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - rag
  - automation
  tech_stack:
  - openai
  - rag
  maturity_level: intermediate
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - '```'
  - for chunk sizes
  - │   │   └── ontology
  - '### graph'
  - '├── Makefile                        # Development commands'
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
- comprehensive_guide
- vector
- embeddings
- prompt
last_updated: '2025-12-04T20:49:01.961815'
---

# AI Framework Builder - Project Structure

## Directory Layout

```
Workflow Development/
├── build/                          # Core build system
│   ├── __init__.py
│   ├── build_all.py               # Main build script
│   ├── cli.py                     # Command-line interface (1000+ lines)
│   ├── mcp_server.py              # MCP server implementation
│   ├── config/
│   │   ├── build.yaml             # Build configuration
│   │   └── ontology.yaml          # Semantic ontology definitions
│   ├── schemas/
│   │   ├── guide.schema.json      # JSON schema for guides
│   │   ├── code-example.schema.json
│   │   └── knowledge-graph.schema.json
│   └── src/
│       ├── __init__.py            # Module exports
│       ├── parser.py              # Markdown parsing (mistune v3)
│       ├── transformer.py         # Multi-format transformation
│       ├── validator.py           # Schema validation
│       ├── linker.py              # Cross-references & entities
│       ├── chunker.py             # Semantic chunking
│       ├── search.py              # BM25 search index
│       ├── embeddings.py          # Vector embeddings & FAISS
│       ├── retriever.py           # RAG retrieval pipeline
│       └── graph.py               # Knowledge graph & GraphRAG
├── ai-ready/                       # Generated outputs
│   ├── json/
│   │   ├── guides/                # 23 JSON guide files
│   │   ├── collections/
│   │   │   └── all-code-examples.json
│   │   └── index.json             # Master index
│   ├── yaml/
│   │   ├── guides/                # 23 YAML guide files
│   │   └── index.yaml
│   ├── jsonld/
│   │   └── guides/                # 23 JSON-LD guide files
│   ├── graph/
│   │   ├── link-graph.json        # Cross-reference graph
│   │   ├── entities.json          # Extracted entities
│   │   ├── topic-clusters.json    # Topic clustering
│   │   └── knowledge-graph.json   # Full knowledge graph
│   ├── embeddings/
│   │   ├── chunks.json            # Semantic chunks
│   │   ├── cache/                 # Embedding cache
│   │   ├── vector-index.faiss     # FAISS index
│   │   └── vector-index.json      # Index metadata
│   └── search/
│       └── bm25-index.json        # BM25 search index
├── tests/                          # Test suite
│   ├── __init__.py
│   ├── test_parser.py
│   └── test_transformer.py
├── .github/workflows/              # CI/CD automation
│   ├── build.yml                  # Main build workflow
│   ├── validate-pr.yml            # PR validation
│   └── scheduled-rebuild.yml      # Weekly rebuilds
├── pyproject.toml                  # Project configuration
├── Makefile                        # Development commands
└── mcp-config.json                 # MCP server configuration
```

## Source Modules (build/src/)

### parser.py
- `MarkdownParser` - Main parser using mistune v3
- `ParsedDocument` - Structured document model
- `SectionData`, `CodeExample`, `TableData`, `LinkData` - Data models

### transformer.py
- `JSONTransformer` - Produces structured JSON
- `YAMLTransformer` - Produces YAML with anchors
- `JSONLDTransformer` - Produces semantic JSON-LD
- `TransformedGuide` - Output model

### validator.py
- `SchemaValidator` - JSON Schema validation
- `ValidationResult`, `ValidationIssue` - Result models

### linker.py
- `LinkResolver` - Resolves internal links between guides
- `EntityExtractor` - Extracts technologies, concepts, patterns
- `TopicClusterer` - Clusters guides by topic similarity
- `LinkGraph` - Graph data structure

### chunker.py
- `SemanticChunker` - Intelligent document chunking
- `ChunkingConfig` - Configuration for chunk sizes
- `SemanticChunk` - Chunk data model

### search.py
- `BM25Index` - BM25 ranking algorithm implementation
- `SearchIndexBuilder` - Builds index from guides
- `SearchResult`, `SearchResponse` - Result models

### embeddings.py
- `EmbeddingProvider` - Abstract base class
- `OpenAIEmbeddings` - OpenAI text-embedding-3-small
- `LocalEmbeddings` - Sentence Transformers
- `MockEmbeddings` - Deterministic mock for testing
- `VectorIndex` - FAISS-based vector index
- `HybridSearcher` - Combines BM25 + vector search
- `EmbeddingIndexBuilder` - Builds index from chunks

### retriever.py
- `RAGRetriever` - Main retrieval orchestrator
- `ContextAssembler` - Assembles context for prompts
- `RetrievedContext`, `RetrievalResult`, `RAGPrompt` - Data models
- `RetrieverConfig`, `ContextConfig` - Configuration

### graph.py
- `KnowledgeGraph` - Graph data structure
- `KnowledgeGraphBuilder` - Builds graph from guides
- `GraphRetriever` - Graph-based retrieval
- `GraphNode`, `GraphEdge` - Node/edge models
- `NodeType`, `EdgeType` - Type enumerations

## Configuration Files

### pyproject.toml
- Project metadata and dependencies
- Optional dependency groups: embeddings, graph, mcp, dev
- Tool configurations: ruff, mypy, pytest

### build/config/build.yaml
- Source directory patterns
- Output directory structure
- Format-specific settings
- Exclusion patterns

### build/config/ontology.yaml
- Semantic class definitions (Guide, Section, Concept, etc.)
- Relationship types (CONTAINS, REFERENCES, IMPLEMENTS, etc.)
- Property definitions
