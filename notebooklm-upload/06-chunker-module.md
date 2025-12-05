---
id: 06-chunker-module
title: Chunker Module (build/src/chunker.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  tech_stack:
  - python
  - rag
  maturity_level: beginner
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - for chunk sizes and behavior
implementation_complexity: low
best_for: []
dependencies: []
related_patterns:
- rag
anti_patterns: []
tags:
- rag
- context
- comprehensive_guide
- vector
- agent
- embeddings
- memory
last_updated: '2025-12-04T20:49:02.012994'
---

# Chunker Module (build/src/chunker.py)

## Purpose

Perform semantic chunking of documents for RAG (Retrieval-Augmented Generation) optimization. Creates appropriately-sized text chunks that preserve context and meaning.

## Key Classes

### SemanticChunker

The main chunking class that intelligently splits documents.

```python
from build.src.chunker import SemanticChunker, ChunkingConfig

config = ChunkingConfig(target_size=400, max_size=800, min_size=100)
chunker = SemanticChunker(config)
chunks = chunker.chunk_guide(guide)
```

### ChunkingConfig

Configuration for chunk sizes and behavior.

```python
@dataclass
class ChunkingConfig:
    target_size: int = 400     # Target tokens per chunk
    max_size: int = 800        # Maximum tokens per chunk
    min_size: int = 100        # Minimum tokens per chunk
    overlap: int = 50          # Token overlap between chunks
    preserve_code: bool = True  # Never split code blocks
    preserve_tables: bool = True # Never split tables
```

### SemanticChunk

The output model for each chunk.

```python
class SemanticChunk(BaseModel):
    id: str                    # Unique chunk ID
    guide_id: str              # Source guide
    section_id: str            # Source section
    section_title: str         # Section heading
    content: str               # Chunk text
    token_estimate: int        # Estimated token count
    chunk_index: int           # Position in document
    chunk_type: str            # "text", "code", "table", "mixed"
    has_code: bool             # Contains code block
    has_table: bool            # Contains table
    code_languages: list[str]  # Languages in code blocks
    keywords: list[str]        # Extracted keywords
```

## Chunking Algorithm

### 1. Section-Aware Splitting

The chunker respects document structure:

```
Document
├── Section 1 (2000 tokens)
│   ├── Chunk 1.1 (400 tokens)
│   ├── Chunk 1.2 (400 tokens)
│   ├── Chunk 1.3 (400 tokens)
│   ├── Chunk 1.4 (400 tokens)
│   └── Chunk 1.5 (400 tokens)
├── Section 2 (600 tokens)
│   └── Chunk 2.1 (600 tokens)  # Single chunk, under max
└── Section 3 (300 tokens)
    └── Chunk 3.1 (300 tokens)  # Single chunk
```

### 2. Code Block Preservation

Code blocks are never split mid-block:

```python
# This entire code block stays together
def example_function():
    """
    Even if this block is 500 tokens,
    it stays as one chunk or gets its own chunk.
    """
    for i in range(100):
        process(i)
    return result
```

### 3. Table Preservation

Tables remain intact:

```
| Header 1 | Header 2 | Header 3 |
|----------|----------|----------|
| Cell 1   | Cell 2   | Cell 3   |
| Cell 4   | Cell 5   | Cell 6   |
```

### 4. Overlap for Context

Chunks overlap to maintain context:

```
Chunk 1: "...understanding RAG systems requires knowledge of embeddings..."
                                                    ↓ overlap
Chunk 2: "...knowledge of embeddings and vector databases for similarity..."
                                        ↓ overlap
Chunk 3: "...vector databases for similarity search enable fast retrieval..."
```

## Token Estimation

Uses tiktoken for accurate token counting:

```python
import tiktoken

class SemanticChunker:
    def __init__(self, config: ChunkingConfig):
        self._config = config
        try:
            self._tokenizer = tiktoken.get_encoding("cl100k_base")
        except ImportError:
            self._tokenizer = None

    def count_tokens(self, text: str) -> int:
        if self._tokenizer:
            return len(self._tokenizer.encode(text))
        # Fallback: estimate 4 characters per token
        return len(text) // 4
```

## Keyword Extraction

Each chunk gets extracted keywords for filtering:

```python
def extract_keywords(self, text: str) -> list[str]:
    # Remove code blocks
    text_no_code = re.sub(r"```[\s\S]*?```", "", text)

    # Extract significant words
    words = re.findall(r"\b[A-Za-z][a-z]{3,}\b", text_no_code)

    # Filter common words, keep technical terms
    keywords = [w for w in words if w.lower() not in STOP_WORDS]

    # Return top keywords by frequency
    return list(Counter(keywords).most_common(10))
```

## Chunk Type Detection

```python
def detect_chunk_type(self, content: str) -> str:
    has_code = "```" in content
    has_table = "|" in content and "---" in content

    if has_code and has_table:
        return "mixed"
    elif has_code:
        return "code"
    elif has_table:
        return "table"
    else:
        return "text"
```

## Output Format

```json
{
  "metadata": {
    "total_chunks": 106,
    "total_tokens": 28589,
    "generated_at": "2025-11-27T12:00:00Z"
  },
  "chunks": [
    {
      "id": "memory-architecture-guide:overview:0",
      "guide_id": "memory-architecture-guide",
      "section_id": "overview",
      "section_title": "Overview",
      "content": "Implementing long-term memory systems beyond basic RAG...",
      "token_estimate": 387,
      "chunk_index": 0,
      "chunk_type": "text",
      "has_code": false,
      "has_table": false,
      "code_languages": [],
      "keywords": ["memory", "systems", "RAG", "agents", "persistent"]
    }
  ]
}
```

## Current Statistics

| Metric | Value |
|--------|-------|
| Total Chunks | 106 |
| Total Tokens | 28,589 |
| Average Chunk Size | 270 tokens |
| Chunks with Code | 42 |
| Chunks with Tables | 12 |

## Usage in Build Process

```python
from build.src.chunker import SemanticChunker, ChunkingConfig

config = ChunkingConfig(target_size=400, max_size=800, min_size=100)
chunker = SemanticChunker(config)

all_chunks = []
for guide in guides:
    chunks = chunker.chunk_guide(guide)
    all_chunks.extend(chunks)

# Save chunks
chunks_data = {
    "metadata": {
        "total_chunks": len(all_chunks),
        "total_tokens": sum(c.token_estimate for c in all_chunks),
        "generated_at": datetime.now().isoformat(),
    },
    "chunks": [c.model_dump() for c in all_chunks],
}
chunks_path.write_text(json.dumps(chunks_data, indent=2))
```

## Why Semantic Chunking Matters

| Naive Chunking | Semantic Chunking |
|----------------|-------------------|
| Split at 500 chars | Split at section boundaries |
| May cut mid-sentence | Preserves complete sentences |
| Splits code blocks | Keeps code blocks intact |
| No context overlap | Overlapping for continuity |
| Fixed size | Adaptive to content type |
| No metadata | Rich metadata per chunk |

Semantic chunking improves RAG retrieval quality by ensuring chunks are:
1. Contextually coherent
2. Self-contained
3. Appropriately sized
4. Metadata-rich for filtering
