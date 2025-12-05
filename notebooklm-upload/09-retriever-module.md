---
id: 09-retriever-module
title: Retriever Module (build/src/retriever.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - automation
  tech_stack:
  - langchain
  - python
  - rag
  maturity_level: beginner
  use_cases:
  - Output
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - for retrieval behavior
  - for context assembly
implementation_complexity: low
best_for:
- Output
dependencies: []
related_patterns:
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
last_updated: '2025-12-04T20:49:02.057826'
---

# Retriever Module (build/src/retriever.py)

## Purpose

Implement the RAG (Retrieval-Augmented Generation) pipeline that retrieves relevant context and assembles it into prompts for AI consumption.

## Key Classes

### RAGRetriever

The main retrieval orchestrator.

```python
from build.src.retriever import RAGRetriever, RetrieverConfig

config = RetrieverConfig(
    top_k=10,
    search_method="hybrid",
    vector_weight=0.6
)

retriever = RAGRetriever(
    vector_index=vector_index,
    bm25_index=bm25_index,
    embedding_provider=provider,
    config=config
)

# Get raw contexts
result = retriever.retrieve("How do I implement memory?")

# Get assembled prompt
rag_prompt = retriever.retrieve_and_assemble("How do I implement memory?")
```

### RetrieverConfig

Configuration for retrieval behavior.

```python
@dataclass
class RetrieverConfig:
    top_k: int = 10                    # Results to retrieve
    search_method: str = "hybrid"      # "vector", "keyword", or "hybrid"
    vector_weight: float = 0.6         # Weight for vector in hybrid
    context_config: ContextConfig      # Context assembly config
    rerank: bool = False               # Enable reranking
    rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
```

### ContextConfig

Configuration for context assembly.

```python
@dataclass
class ContextConfig:
    max_tokens: int = 4000             # Token budget
    max_contexts: int = 10             # Max context pieces
    include_metadata: bool = True      # Include source info
    dedup_threshold: float = 0.9       # Similarity for dedup
    format: str = "markdown"           # "markdown", "xml", or "json"
```

### ContextAssembler

Assembles retrieved contexts into a coherent prompt.

```python
from build.src.retriever import ContextAssembler, ContextConfig

config = ContextConfig(max_tokens=4000, format="markdown")
assembler = ContextAssembler(config)

rag_prompt = assembler.assemble(contexts, query="...")
```

## Search Methods

### 1. Vector Search

Pure semantic similarity using embeddings.

```python
config = RetrieverConfig(search_method="vector")
```

**Best for:**
- Conceptual queries ("explain RAG patterns")
- Synonym matching
- Finding related content

### 2. Keyword Search

BM25 lexical matching.

```python
config = RetrieverConfig(search_method="keyword")
```

**Best for:**
- Specific term searches
- Technical names (LangChain, FAISS)
- Exact phrase matching

### 3. Hybrid Search

Combines both using Reciprocal Rank Fusion.

```python
config = RetrieverConfig(
    search_method="hybrid",
    vector_weight=0.6  # 60% vector, 40% keyword
)
```

**Best for:**
- General queries
- Balancing precision and recall

## Data Models

### RetrievedContext

A single piece of retrieved context.

```python
class RetrievedContext(BaseModel):
    id: str                    # Chunk/document ID
    content: str               # Text content
    source: str                # Guide ID
    section: str               # Section title
    relevance_score: float     # Search score
    token_count: int           # Token estimate
    metadata: dict[str, Any]   # Additional metadata
```

### RetrievalResult

Complete retrieval result.

```python
class RetrievalResult(BaseModel):
    query: str                         # Original query
    contexts: list[RetrievedContext]   # Retrieved contexts
    total_tokens: int                  # Total token count
    retrieval_method: str              # Method used
    took_ms: float                     # Retrieval time
```

### RAGPrompt

Assembled RAG prompt.

```python
class RAGPrompt(BaseModel):
    system_prompt: str         # System instructions
    context_block: str         # Formatted context
    user_query: str            # Original query
    total_tokens: int          # Total token count
    sources: list[str]         # Source guide IDs
```

## Context Assembly

### Deduplication

Removes near-duplicate contexts using Jaccard similarity:

```python
def _deduplicate(self, contexts: list[RetrievedContext]) -> list[RetrievedContext]:
    result = []
    seen_content = []

    for ctx in contexts:
        is_duplicate = False
        for seen in seen_content:
            similarity = self._jaccard_similarity(ctx.content, seen)
            if similarity > self._config.dedup_threshold:
                is_duplicate = True
                break

        if not is_duplicate:
            result.append(ctx)
            seen_content.append(ctx.content)

    return result
```

### Token Budgeting

Selects contexts within token budget:

```python
def _select_within_budget(self, contexts):
    selected = []
    total_tokens = 0

    for ctx in contexts:
        ctx_tokens = ctx.token_count or self.count_tokens(ctx.content)

        if total_tokens + ctx_tokens > self._config.max_tokens:
            continue

        selected.append(ctx)
        total_tokens += ctx_tokens

    return selected, total_tokens
```

### Output Formats

#### Markdown Format

```markdown
# Relevant Documentation

## [1] Memory Architecture Guide - Overview
*Source: memory-architecture-guide*

Implementing long-term memory systems beyond basic RAG...

## [2] RAG Implementation Guide - Chunking
*Source: rag-implementation-guide*

Chunk sizes should be 400-800 tokens...
```

#### XML Format

```xml
<documentation>
  <context id="1" source="memory-architecture-guide">
    <section>Overview</section>
    <content>Implementing long-term memory systems...</content>
  </context>
  <context id="2" source="rag-implementation-guide">
    <section>Chunking</section>
    <content>Chunk sizes should be 400-800 tokens...</content>
  </context>
</documentation>
```

#### JSON Format

```json
{
  "documentation": [
    {
      "id": 1,
      "source": "memory-architecture-guide",
      "section": "Overview",
      "content": "Implementing long-term memory systems..."
    }
  ]
}
```

## Reranking (Optional)

Uses cross-encoder for improved relevance:

```python
config = RetrieverConfig(
    rerank=True,
    rerank_model="cross-encoder/ms-marco-MiniLM-L-6-v2"
)
```

Reranking scores each (query, document) pair directly, improving precision.

## CLI Commands

```bash
# RAG search with keyword method
python -m build.cli rag-search "memory for agents" --method keyword

# RAG search with hybrid method
python -m build.cli rag-search "RAG patterns" --method hybrid --limit 5

# Generate RAG prompt
python -m build.cli rag-prompt "explain embeddings" --max-tokens 2000 --format markdown
```

## Example Output

```
Generated RAG Prompt

Query: How do I implement memory for AI agents?
Total tokens: ~1,200
Sources: 3

System Prompt:
You are a helpful AI assistant with access to documentation
about AI agent development frameworks...

Context Block:
# Relevant Documentation

## [1] Memory Architecture Guide - Overview
*Source: memory-architecture-guide*

Implementing long-term memory systems beyond basic RAG
for persistent, context-aware AI agents...

## [2] Memory Architecture Guide - Implementation
*Source: memory-architecture-guide*

Combine multiple memory types for comprehensive agent memory...

Sources:
  - memory-architecture-guide
  - long-running-agent-harness-guide
```

## Factory Functions

### create_retriever

```python
from build.src.retriever import create_retriever

retriever = create_retriever(
    chunks_path="ai-ready/embeddings/chunks.json",
    vector_index_path="ai-ready/embeddings/vector-index",
    bm25_index_path="ai-ready/search/bm25-index.json",
    embedding_provider_type="local"
)
```

### load_retriever_from_outputs

```python
from build.src.retriever import load_retriever_from_outputs

retriever = load_retriever_from_outputs(
    output_dir="ai-ready",
    embedding_provider_type="mock"
)
```
