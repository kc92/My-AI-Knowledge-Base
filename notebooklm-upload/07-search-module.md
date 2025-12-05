---
id: 07-search-module
title: Search Module (build/src/search.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - rag
  tech_stack:
  - python
  - rag
  maturity_level: advanced
  use_cases:
  - Search Results
  - Values |
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- Search Results
- Values |
dependencies: []
related_patterns:
- rag
anti_patterns: []
tags:
- rag
- context
- comprehensive_guide
- vector
- embeddings
- memory
last_updated: '2025-12-04T20:49:02.026897'
---

# Search Module (build/src/search.py)

## Purpose

Implement BM25 (Best Matching 25) full-text search with faceted filtering for the documentation knowledge base.

## Key Classes

### BM25Index

The main search index implementation.

```python
from build.src.search import BM25Index

index = BM25Index()
index.add_document(doc_id="doc1", content="...", title="...", metadata={...})
index.build()
results = index.search("query", limit=10)
```

### SearchIndexBuilder

Builds the search index from transformed guides.

```python
from build.src.search import SearchIndexBuilder

builder = SearchIndexBuilder()
for guide in guides:
    builder.add_guide(guide)
search_index = builder.build()
```

### SearchResult

A single search result.

```python
class SearchResult(BaseModel):
    id: str                    # Document ID
    guide_id: str              # Source guide
    title: str                 # Document title
    section: str               # Section name
    content_preview: str       # Snippet with matches
    score: float               # Relevance score
    highlights: list[str]      # Highlighted matches
    metadata: dict[str, Any]   # Additional metadata
```

### SearchResponse

Complete search response.

```python
class SearchResponse(BaseModel):
    query: str                 # Original query
    total_results: int         # Total matches
    results: list[SearchResult]
    facets: dict[str, dict[str, int]]  # Facet counts
    took_ms: float             # Search time
```

## BM25 Algorithm

BM25 is an industry-standard ranking function:

```
score(D, Q) = Σ IDF(qi) · (f(qi, D) · (k1 + 1)) / (f(qi, D) + k1 · (1 - b + b · |D|/avgdl))
```

Where:
- `f(qi, D)` = frequency of term qi in document D
- `|D|` = document length
- `avgdl` = average document length
- `k1` = term frequency saturation (default: 1.2)
- `b` = length normalization (default: 0.75)

### Implementation

```python
class BM25Index:
    K1 = 1.2  # Term frequency saturation
    B = 0.75  # Length normalization

    def _compute_bm25_score(self, doc_id: str, query_tokens: list[str]) -> float:
        score = 0.0
        doc_length = self._doc_lengths.get(doc_id, 0)

        for term in query_tokens:
            if term not in self._inverted_index:
                continue
            if doc_id not in self._inverted_index[term]:
                continue

            # Term frequency in document
            tf = self._inverted_index[term][doc_id]

            # Document frequency
            df = self._doc_frequency.get(term, 0)

            # IDF component
            idf = math.log((self._total_docs - df + 0.5) / (df + 0.5) + 1)

            # TF component with length normalization
            tf_component = (tf * (self.K1 + 1)) / (
                tf + self.K1 * (1 - self.B + self.B * doc_length / self._avg_doc_length)
            )

            score += idf * tf_component

        return score
```

## Faceted Filtering

The index supports filtering by:

| Facet | Description | Example Values |
|-------|-------------|----------------|
| `category` | Guide category | architecture, implementation, operations |
| `difficulty` | Difficulty level | beginner, intermediate, advanced |
| `tags` | Content tags | RAG, memory, embeddings |
| `has_code` | Contains code | yes, no |

### Usage

```python
results = index.search(
    "RAG implementation",
    filters={
        "category": "architecture",
        "difficulty": "advanced"
    },
    limit=10
)
```

## Title Boosting

Titles are weighted 3x more than content:

```python
def add_document(self, doc_id, content, title, ...):
    # Title gets more weight by repeating it
    tokens = self._tokenize(f"{title} {title} {title} {content}")
```

## Tokenization

```python
def _tokenize(self, text: str) -> list[str]:
    # Convert to lowercase
    text = text.lower()

    # Remove code blocks (don't index code for text search)
    text = re.sub(r"```[\s\S]*?```", " ", text)

    # Remove URLs
    text = re.sub(r"https?://\S+", " ", text)

    # Extract words
    tokens = re.findall(r"\b[a-z][a-z0-9]*\b", text)

    # Filter very short tokens
    tokens = [t for t in tokens if len(t) > 1]

    return tokens
```

## Index Structure

```python
class BM25Index:
    def __init__(self):
        # Document storage
        self._documents: dict[str, dict] = {}

        # Inverted index: term -> {doc_id -> term_frequency}
        self._inverted_index: dict[str, dict[str, int]] = {}

        # Document lengths
        self._doc_lengths: dict[str, int] = {}

        # Average document length
        self._avg_doc_length: float = 0.0

        # Document frequency: term -> doc count
        self._doc_frequency: dict[str, int] = {}

        # Total documents
        self._total_docs: int = 0

        # Facets
        self._facets: dict[str, dict[str, set[str]]] = {
            "category": {},
            "difficulty": {},
            "tags": {},
            "has_code": {},
        }
```

## Persistence

```python
# Save index
index.save("ai-ready/search/bm25-index.json")

# Load index
index = BM25Index.load("ai-ready/search/bm25-index.json")
```

## Current Statistics

| Metric | Value |
|--------|-------|
| Total Documents | 696 |
| Unique Terms | 4,640 |
| Average Doc Length | 156 tokens |

## CLI Commands

```bash
# Basic search
python -m build.cli search "RAG implementation"

# Search with filters
python -m build.cli search "memory" --category architecture --limit 5

# Search with difficulty filter
python -m build.cli search "embeddings" --difficulty advanced
```

## Example Search Results

```
Query: "RAG implementation"
Found 111 results in 1.2ms

1. RAG Implementation Guide (November 2025) - RAG Implementation Guide
   Score: 8.893
   Preview: "Complete guide to implementing RAG systems..."

2. RAG Implementation Guide (November 2025) - 4. Contextual RAG
   Score: 8.802
   Preview: "Contextual RAG adds document-level context..."

3. RAG Implementation Guide (November 2025) - CRAG (Corrective RAG)
   Score: 8.628
   Preview: "CRAG implements self-correction mechanisms..."
```

## Search vs Vector Search

| BM25 Search | Vector Search |
|-------------|---------------|
| Lexical matching | Semantic similarity |
| Exact term matches | Conceptual matches |
| Fast, no ML required | Requires embeddings |
| Good for specific terms | Good for meaning |
| Interpretable scores | Opaque similarity |

The system supports both and can combine them via hybrid search.
