---
id: 10-graph-module
title: Graph Module (build/src/graph.py)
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
  maturity_level: advanced
  use_cases:
  - '= "has_example"  # Guide has code example'
  - Nodes | 596 |
  - '= "code_example" # Code blocks'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- '= "has_example"  # Guide has code example'
- Nodes | 596 |
- '= "code_example" # Code blocks'
dependencies: []
related_patterns:
- multi-agent
- rag
- guardrails
anti_patterns: []
tags:
- llm
- rag
- tools
- context
- memory
- workflow
- comprehensive_guide
- vector
- agent
- embeddings
last_updated: '2025-12-04T20:49:02.075013'
---

# Graph Module (build/src/graph.py)

## Purpose

Implement a knowledge graph for GraphRAG capabilities including multi-hop reasoning, concept linking, and relationship-based retrieval.

## Key Classes

### KnowledgeGraph

The core graph data structure.

```python
from build.src.graph import KnowledgeGraph, GraphNode, GraphEdge

graph = KnowledgeGraph()
graph.add_node(GraphNode(id="node1", type=NodeType.CONCEPT, label="RAG"))
graph.add_edge(GraphEdge(source="guide1", target="node1", type=EdgeType.REFERENCES))
```

**Capabilities:**
- Add/get nodes and edges
- Find neighbors with filtering
- Path finding between nodes
- Extract subgraphs

### KnowledgeGraphBuilder

Builds the graph from transformed guides.

```python
from build.src.graph import KnowledgeGraphBuilder

builder = KnowledgeGraphBuilder()
graph = builder.build_from_guides(guides)
```

**Build Process:**
1. Create document structure nodes (guides, sections)
2. Extract concepts and technologies
3. Create cross-reference edges
4. Build semantic relationships

### GraphRetriever

Graph-based retrieval for multi-hop reasoning.

```python
from build.src.graph import GraphRetriever

retriever = GraphRetriever(graph)
result = retriever.multi_hop_query("RAG with embeddings", max_hops=2)
related = retriever.get_related_guides("memory-architecture-guide")
```

## Node Types

```python
class NodeType(str, Enum):
    GUIDE = "guide"              # Document nodes
    SECTION = "section"          # Section nodes
    CONCEPT = "concept"          # AI/ML concepts
    TECHNOLOGY = "technology"    # Tools and frameworks
    PATTERN = "pattern"          # Design patterns
    CODE_EXAMPLE = "code_example" # Code blocks
    ENTITY = "entity"            # Generic entities
```

## Edge Types

```python
class EdgeType(str, Enum):
    # Document structure
    CONTAINS = "contains"        # Guide contains section
    PART_OF = "part_of"          # Section part of guide

    # References
    REFERENCES = "references"    # Guide references concept
    REFERENCED_BY = "referenced_by"

    # Semantic relationships
    RELATED_TO = "related_to"    # Concepts are related
    IMPLEMENTS = "implements"    # Implements a pattern
    EXTENDS = "extends"          # Extends another concept
    USES = "uses"                # Guide uses technology
    DEPENDS_ON = "depends_on"    # Dependency relationship

    # Concept relationships
    IS_A = "is_a"                # Taxonomy relationship
    HAS_EXAMPLE = "has_example"  # Guide has code example
    SIMILAR_TO = "similar_to"    # Similarity relationship
```

## Graph Structure

```
                    ┌─────────────────┐
                    │  Guide Node     │
                    │ (GUIDE)         │
                    └────────┬────────┘
                             │ CONTAINS
              ┌──────────────┼──────────────┐
              ▼              ▼              ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │ Section  │  │ Section  │  │  Code    │
        │ (SECTION)│  │ (SECTION)│  │(CODE_EX) │
        └──────────┘  └──────────┘  └──────────┘

                    ┌─────────────────┐
                    │  Guide Node     │──── USES ────▶ Technology
                    └────────┬────────┘
                             │ REFERENCES
                             ▼
                    ┌─────────────────┐
                    │  Concept Node   │──RELATED_TO──▶ Other Concept
                    │ (CONCEPT)       │
                    └─────────────────┘
```

## Multi-Hop Reasoning

### Path Finding

Find paths between nodes:

```python
paths = graph.get_path(start="concept:rag", end="memory-architecture-guide", max_hops=3)

# Returns paths like:
# ["concept:rag", "rag-implementation-guide", "memory-architecture-guide"]
# ["concept:rag", "concept:embeddings", "memory-architecture-guide"]
```

### Context Expansion

Expand from seed nodes:

```python
subgraph = retriever.expand_context(
    seed_nodes=["concept:rag", "concept:embeddings"],
    max_hops=2,
    max_nodes=20
)
```

### Multi-Hop Query

```python
result = retriever.multi_hop_query("RAG with embeddings", max_hops=2)

# Returns:
{
    "query": "RAG with embeddings",
    "concepts_found": ["Rag", "Embeddings"],
    "paths": [
        {"from": "Rag", "to": "RAG Implementation Guide", "path": ["Rag", "RAG Implementation Guide"]},
        {"from": "Embeddings", "to": "Memory Architecture Guide", "path": ["Embeddings", "Vector Store", "Memory Architecture Guide"]}
    ],
    "related_guides": [
        {"id": "rag-implementation-guide", "title": "RAG Implementation Guide"},
        {"id": "memory-architecture-guide", "title": "Memory Architecture Guide"}
    ]
}
```

## Concept Extraction

### Concept Patterns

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

### Technology Patterns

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

## Semantic Relationships

The builder creates RELATED_TO edges between concepts that co-occur:

```python
def _create_semantic_relationships(self):
    # Group concepts by co-occurrence in guides
    concept_guides: dict[str, set[str]] = {}

    for edge in self._graph.edges:
        if edge.type == EdgeType.REFERENCES:
            node = self._graph.nodes.get(edge.target)
            if node and node.type == NodeType.CONCEPT:
                concept_guides[edge.target].add(edge.source)

    # Create RELATED_TO edges for concepts in 2+ common guides
    for c1, c2 in combinations(concept_ids, 2):
        shared_guides = concept_guides[c1] & concept_guides[c2]
        if len(shared_guides) >= 2:
            weight = len(shared_guides) / max(len(concept_guides[c1]), len(concept_guides[c2]))
            self._graph.add_edge(GraphEdge(
                source=c1,
                target=c2,
                type=EdgeType.RELATED_TO,
                weight=weight
            ))
```

## Persistence

```python
from build.src.graph import save_graph, load_graph

# Save graph
save_graph(graph, "ai-ready/graph/knowledge-graph.json")

# Load graph
graph = load_graph("ai-ready/graph/knowledge-graph.json")
```

## CLI Commands

```bash
# Build knowledge graph
python -m build.cli build-graph

# Graph-based query
python -m build.cli graph-query "embeddings and vector search" --max-hops 2

# Find related guides
python -m build.cli graph-related memory-architecture-guide --limit 5
```

## Current Statistics

| Metric | Value |
|--------|-------|
| Total Nodes | 1,697 |
| Total Edges | 1,910 |
| Guide Nodes | 23 |
| Section Nodes | 1,031 |
| Concept Nodes | 24 |
| Technology Nodes | 23 |
| Code Example Nodes | 596 |

## Example Query Output

```
Graph Query: RAG with embeddings

Concepts found:
  - Rag
  - Embeddings
  - Embedding

Reasoning paths:
  Rag -> Guardrails Implementation Guide
  Rag -> Guardrails -> Guardrails Implementation Guide
  Embeddings -> Rag -> Guardrails Implementation Guide
  Rag -> Multi-Agent Orchestration Guide
  Rag -> Context Window -> Multi-Agent Orchestration Guide

Related guides:
  - Guardrails Implementation Guide
  - Multi-Agent Orchestration Guide
  - Agentic AI Patterns Guide
  - Memory Architecture Guide
  - RAG Implementation Guide
```

## Why GraphRAG?

| Standard RAG | GraphRAG |
|--------------|----------|
| Retrieves by similarity | Retrieves by relationships |
| No concept linking | Links related concepts |
| Single-hop retrieval | Multi-hop reasoning |
| Flat document view | Structured knowledge |
| Limited context | Expanded context via graph |

GraphRAG enables:
- Finding non-obvious connections
- Answering complex multi-part questions
- Understanding document relationships
- Concept-based navigation
