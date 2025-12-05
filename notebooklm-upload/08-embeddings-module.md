---
id: 08-embeddings-module
title: Embeddings Module (build/src/embeddings.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - rag
  tech_stack:
  - openai
  - python
  - rag
  maturity_level: intermediate
  use_cases:
  - '|'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - (default 384)
implementation_complexity: medium
best_for:
- '|'
dependencies: []
related_patterns:
- rag
anti_patterns: []
tags:
- rag
- comprehensive_guide
- vector
- embeddings
- memory
last_updated: '2025-12-04T20:49:02.041430'
---

# Embeddings Module (build/src/embeddings.py)

## Purpose

Generate vector embeddings for semantic search and build FAISS indexes for fast similarity retrieval. Supports multiple embedding providers.

## Embedding Providers

### OpenAIEmbeddings

Uses OpenAI's text-embedding-3-small model.

```python
from build.src.embeddings import OpenAIEmbeddings

provider = OpenAIEmbeddings(model="text-embedding-3-small")
embeddings = provider.embed(["text 1", "text 2"])
```

**Specifications:**
- Model: text-embedding-3-small
- Dimension: 1536
- Requires: OPENAI_API_KEY environment variable
- Cost: ~$0.02 per 1M tokens

### LocalEmbeddings

Uses Sentence Transformers for local embedding generation.

```python
from build.src.embeddings import LocalEmbeddings

provider = LocalEmbeddings(model="all-MiniLM-L6-v2")
embeddings = provider.embed(["text 1", "text 2"])
```

**Specifications:**
- Model: all-MiniLM-L6-v2 (default)
- Dimension: 384
- Runs locally, no API needed
- Good balance of speed and quality

### MockEmbeddings

Deterministic mock for testing without external dependencies.

```python
from build.src.embeddings import MockEmbeddings

provider = MockEmbeddings(dimension=384)
embeddings = provider.embed(["text 1", "text 2"])
```

**Specifications:**
- Dimension: Configurable (default 384)
- Deterministic: Same text always produces same embedding
- Uses SHA-256 hash for reproducibility

## Provider Comparison

| Provider | Model | Dimension | Speed | Quality | Cost |
|----------|-------|-----------|-------|---------|------|
| OpenAI | text-embedding-3-small | 1536 | Fast | Excellent | $0.02/1M |
| Local | all-MiniLM-L6-v2 | 384 | Medium | Good | Free |
| Mock | hash-based | 384 | Instant | N/A | Free |

## VectorIndex

FAISS-based vector index for similarity search.

```python
from build.src.embeddings import VectorIndex

index = VectorIndex(dimension=384, index_type="flat")
index.add(doc_id="doc1", embedding=[...], content="...", metadata={...})
results = index.search(query_embedding, k=10)
```

### Index Types

| Type | Description | Use Case |
|------|-------------|----------|
| `flat` | Exact search | Small datasets (<10K) |
| `ivf` | Inverted file index | Medium datasets |
| `hnsw` | Hierarchical NSW | Large datasets, fast |

### Search with Filtering

```python
def filter_fn(metadata: dict) -> bool:
    return metadata.get("category") == "architecture"

results = index.search(query_embedding, k=10, filter_fn=filter_fn)
```

### Persistence

```python
# Save index
index.save("ai-ready/embeddings/vector-index")
# Creates: vector-index.faiss and vector-index.json

# Load index
index = VectorIndex.load("ai-ready/embeddings/vector-index")
```

## HybridSearcher

Combines BM25 and vector search using Reciprocal Rank Fusion (RRF).

```python
from build.src.embeddings import HybridSearcher

searcher = HybridSearcher(
    vector_index=vector_index,
    bm25_index=bm25_index,
    embedding_provider=provider,
    vector_weight=0.6  # 60% vector, 40% keyword
)

results = searcher.search("RAG implementation", k=10)
```

### Reciprocal Rank Fusion

RRF combines rankings from multiple sources:

```
RRF_score(d) = Σ 1 / (k + rank_i(d))
```

Where:
- `k` is a constant (typically 60)
- `rank_i(d)` is the rank of document d in result list i

This gives higher weight to documents that rank well in both searches.

## EmbeddingIndexBuilder

Builds vector index from chunks with caching.

```python
from build.src.embeddings import EmbeddingIndexBuilder, get_embedding_provider

provider = get_embedding_provider("local")
builder = EmbeddingIndexBuilder(provider, cache_dir=Path("cache"))

vector_index = builder.build_from_chunks(chunks)
```

### Caching

Embeddings are cached to avoid recomputation:

```python
# Cache structure
cache/
└── embeddings_cache.json
    {
      "model": "all-MiniLM-L6-v2",
      "embeddings": {
        "abc123...": [0.1, 0.2, ...],  # text_hash -> embedding
        "def456...": [0.3, 0.4, ...]
      }
    }
```

### Batch Processing

```python
# Process in batches for efficiency
for i in range(0, len(texts), batch_size):
    batch = texts[i:i + batch_size]
    embeddings = provider.embed(batch)
```

## Factory Functions

### get_embedding_provider

```python
from build.src.embeddings import get_embedding_provider

# Get provider by type
provider = get_embedding_provider("openai", model="text-embedding-3-small")
provider = get_embedding_provider("local", model="all-MiniLM-L6-v2")
provider = get_embedding_provider("mock", dimension=384)
```

### build_vector_index

```python
from build.src.embeddings import build_vector_index

index = build_vector_index(
    chunks=chunks,
    provider_type="local",
    cache_dir=Path("cache")
)
```

## CLI Commands

```bash
# Build embeddings with mock provider (for testing)
python -m build.cli build-embeddings --provider mock

# Build with local model
python -m build.cli build-embeddings --provider local

# Build with OpenAI
python -m build.cli build-embeddings --provider openai

# RAG search using hybrid method
python -m build.cli rag-search "memory architecture" --method hybrid
```

## Output Files

```
ai-ready/embeddings/
├── chunks.json           # Source chunks
├── cache/
│   └── embeddings_cache.json  # Cached embeddings
├── vector-index.faiss    # FAISS index binary
└── vector-index.json     # Index metadata
```

## Current Statistics

| Metric | Value |
|--------|-------|
| Chunks Indexed | 106 |
| Embedding Dimension | 384 (mock) |
| Index Type | flat |
| Build Time | ~1.6 seconds |

## Vector Search vs BM25

| Aspect | Vector Search | BM25 |
|--------|---------------|------|
| Matching | Semantic similarity | Lexical matching |
| "dog" finds | "canine", "puppy" | Only "dog" |
| Requires | Embedding model | Just tokenization |
| Speed | Depends on index type | Very fast |
| Best for | Conceptual queries | Specific terms |

Hybrid search combines both for best results.
