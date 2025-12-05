---
id: 05-linker-module
title: Linker Module (build/src/linker.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - automation
  tech_stack:
  - langchain
  - langgraph
  - openai
  - anthropic
  - python
  - typescript
  - fastapi
  - rag
  - vector_db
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
- multi-agent
- rag
- guardrails
anti_patterns: []
tags:
- llm
- rag
- context
- memory
- workflow
- comprehensive_guide
- vector
- agent
- embeddings
- prompt
last_updated: '2025-12-04T20:49:01.998771'
---

# Linker Module (build/src/linker.py)

## Purpose

Build cross-references between documents, extract entities (technologies, concepts, patterns), and cluster guides by topic similarity.

## Key Classes

### LinkResolver

Resolves internal links between guides and builds a link graph.

```python
from build.src.linker import LinkResolver

resolver = LinkResolver()
for guide in guides:
    resolver.add_guide(guide)
link_graph = resolver.resolve_all()
```

**Capabilities:**
- Maps markdown links to guide IDs
- Handles various link formats (filename, slug, title)
- Builds bidirectional reference graph
- Tracks broken links

**Link Resolution Logic:**
```python
# Tries multiple matching strategies:
1. Exact match: "memory-architecture-guide" → memory-architecture-guide
2. Filename match: "Memory Architecture Guide.md" → memory-architecture-guide
3. Slug match: "memory_architecture_guide" → memory-architecture-guide
4. Partial match: "memory-architecture" → memory-architecture-guide
```

### LinkGraph

The output data structure containing:

```python
class LinkGraph(BaseModel):
    nodes: dict[str, LinkNode]  # guide_id -> node data
    edges: list[LinkEdge]       # all link relationships
    statistics: dict[str, Any]  # summary stats
```

**LinkNode Fields:**
- `id` - Guide ID
- `title` - Guide title
- `outgoing_links` - Links from this guide
- `incoming_links` - Links to this guide

**Statistics:**
- `total_links` - Total link count
- `cross_references` - Bidirectional links
- `broken_links` - Unresolved links

### EntityExtractor

Extracts named entities from guide content.

```python
from build.src.linker import EntityExtractor

extractor = EntityExtractor()
entity_index = extractor.build_entity_index(guides)
```

**Entity Types:**

| Type | Examples | Pattern |
|------|----------|---------|
| Technology | LangChain, FAISS, OpenAI | Capitalized names, known tech terms |
| Concept | RAG, embeddings, chunking | AI/ML terminology |
| Pattern | retry pattern, caching strategy | "*pattern", "*strategy" phrases |

**Entity Index Structure:**
```json
{
  "statistics": {
    "total_entities": 146,
    "by_type": {
      "technology": 33,
      "concept": 20,
      "pattern": 93
    }
  },
  "entities": [
    {
      "name": "LangChain",
      "type": "technology",
      "total_mentions": 45,
      "guides": ["rag-implementation-guide", "multi-agent-orchestration-guide"]
    }
  ],
  "by_type": {
    "technology": [...],
    "concept": [...],
    "pattern": [...]
  }
}
```

### TopicClusterer

Clusters guides by topic similarity using tag overlap.

```python
from build.src.linker import TopicClusterer

clusterer = TopicClusterer()
clusters = clusterer.cluster_guides(guides)
```

**Algorithm:**
1. Extract tags from each guide
2. Calculate Jaccard similarity between tag sets
3. Group guides with similarity > threshold
4. Identify cluster topics from shared tags

**Output Structure:**
```json
{
  "clusters": [
    {
      "id": "cluster-1",
      "topic": "RAG and Retrieval",
      "guides": ["rag-implementation-guide", "context-engineering-summary"],
      "shared_tags": ["rag", "retrieval", "embeddings"],
      "similarity_score": 0.72
    }
  ]
}
```

## Entity Extraction Patterns

### Technology Detection

```python
TECHNOLOGY_PATTERNS = [
    r"\b(LangChain|LangGraph)\b",
    r"\b(OpenAI|Claude|Anthropic)\b",
    r"\b(FAISS|Pinecone|Weaviate|Chroma)\b",
    r"\b(Python|JavaScript|TypeScript)\b",
    r"\b(FastAPI|Flask|Django)\b",
    r"\b(PostgreSQL|MongoDB|Redis)\b",
    r"\b(Docker|Kubernetes)\b",
    r"\b(AWS|GCP|Azure)\b",
    r"\b(Hugging.?Face|Transformers)\b",
    r"\b(Neo4j|GraphDB)\b",
    r"\b(Ollama|vLLM|llama\.cpp)\b",
]
```

### Concept Detection

```python
CONCEPT_PATTERNS = [
    r"\b(RAG|retrieval.augmented.generation)\b",
    r"\b(embedding|embeddings)\b",
    r"\b(vector.search|semantic.search)\b",
    r"\b(multi-agent|multi.agent)\b",
    r"\b(memory.system|long.term.memory|short.term.memory)\b",
    r"\b(orchestration|workflow)\b",
    r"\b(prompt.engineering|prompting)\b",
    r"\b(fine.tuning|fine-tuning)\b",
    r"\b(guardrails|safety)\b",
    r"\b(context.window|context.length)\b",
    r"\b(tool.use|function.calling)\b",
    r"\b(MCP|model.context.protocol)\b",
    r"\b(chunking|text.splitting)\b",
    r"\b(re.?ranking|reranking)\b",
    r"\b(hybrid.search)\b",
]
```

## Current Statistics

From the 23 processed guides:

| Metric | Value |
|--------|-------|
| Total Links | 41 resolved |
| Broken Links | 33 (external references) |
| Technologies | 33 unique |
| Concepts | 20 unique |
| Patterns | 93 unique |
| Total Entities | 146 |

## Usage in Build Process

```python
from build.src.linker import LinkResolver, EntityExtractor, TopicClusterer

# Build link graph
resolver = LinkResolver()
for guide in guides:
    resolver.add_guide(guide)
link_graph = resolver.resolve_all()

# Save link graph
link_graph_path.write_text(json.dumps(link_graph.model_dump(), indent=2))

# Extract entities
extractor = EntityExtractor()
entity_index = extractor.build_entity_index(guides)

# Save entities
entity_path.write_text(json.dumps(entity_index, indent=2))

# Cluster by topic
clusterer = TopicClusterer()
clusters = clusterer.cluster_guides(guides)

# Save clusters
clusters_path.write_text(json.dumps({"clusters": clusters}, indent=2))
```

## CLI Commands

```bash
# List entities
python -m build.cli entities --type technology --limit 20

# Find related guides
python -m build.cli related memory-architecture-guide
```
