---
id: 04-transformer-module
title: Transformer Module (build/src/transformer.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  tech_stack:
  - python
  - rag
  maturity_level: advanced
  use_cases:
  - complexity
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - format
implementation_complexity: high
best_for:
- complexity
dependencies: []
related_patterns:
- rag
- guardrails
anti_patterns: []
tags:
- rag
- context
- comprehensive_guide
- vector
- agent
- memory
last_updated: '2025-12-04T20:49:01.985989'
---

# Transformer Module (build/src/transformer.py)

## Purpose

Transform parsed documents into multiple output formats optimized for different use cases:
- **JSON** - Structured data for programmatic access
- **YAML** - Human-readable configuration format
- **JSON-LD** - Semantic linked data with ontology

## Key Classes

### JSONTransformer

Produces structured JSON output with full metadata.

```python
from build.src.transformer import JSONTransformer

transformer = JSONTransformer()
guide = transformer.transform(parsed_doc)  # Returns TransformedGuide
transformer.save(parsed_doc, "output.json")
```

### YAMLTransformer

Produces YAML output with anchors for repeated data.

```python
from build.src.transformer import YAMLTransformer

transformer = YAMLTransformer()
transformer.save(parsed_doc, "output.yaml")
```

### JSONLDTransformer

Produces semantic JSON-LD with schema.org vocabulary.

```python
from build.src.transformer import JSONLDTransformer

transformer = JSONLDTransformer()
transformer.save(parsed_doc, "output.jsonld")
```

### TransformedGuide

The output model containing all transformed data.

**Structure:**
```python
class TransformedGuide(BaseModel):
    metadata: GuideMetadata
    structure: GuideStructure
    content: GuideContent
    chunks: list[dict]
```

## Auto-Generated Metadata

The transformer automatically generates:

| Field | Source |
|-------|--------|
| `id` | Slugified filename |
| `title` | First H1 or filename |
| `word_count` | Calculated from content |
| `read_time_minutes` | word_count / 200 |
| `category` | Inferred from content keywords |
| `difficulty` | Inferred from complexity indicators |
| `tags` | Extracted from headings and content |
| `created_at` | File modification time |

### Category Inference

Categories are inferred from content patterns:

```python
CATEGORY_KEYWORDS = {
    "architecture": ["architecture", "design", "system", "structure"],
    "implementation": ["implement", "build", "create", "code"],
    "operations": ["deploy", "monitor", "production", "ops"],
    "security": ["security", "safety", "guardrails", "auth"],
    "integration": ["integrate", "connect", "api", "mcp"],
}
```

### Difficulty Inference

Difficulty is determined by:
- Word count thresholds
- Technical term density
- Code example complexity
- Prerequisite mentions

## JSON Output Format

```json
{
  "metadata": {
    "id": "memory-architecture-guide",
    "title": "Memory Architecture Guide for AI Agents",
    "version": "1.0.0",
    "category": "architecture",
    "difficulty": "advanced",
    "tags": ["memory", "RAG", "persistence", "vector-store"],
    "word_count": 3420,
    "read_time_minutes": 17,
    "code_example_count": 8,
    "table_count": 3,
    "created_at": "2025-11-27T10:30:00Z"
  },
  "structure": {
    "sections": [
      {
        "id": "overview",
        "heading": "Overview",
        "level": 1,
        "content": "Long-term memory systems...",
        "subsections": [...]
      }
    ],
    "table_of_contents": [
      {"id": "overview", "title": "Overview", "level": 1},
      {"id": "implementation", "title": "Implementation", "level": 2}
    ]
  },
  "content": {
    "code_examples": [
      {
        "id": "code-1",
        "language": "python",
        "code": "class MemoryStore:...",
        "description": "Basic memory store implementation",
        "line_count": 25
      }
    ],
    "comparison_tables": [...],
    "internal_links": [
      {"text": "RAG guide", "target": "rag-implementation-guide"}
    ],
    "external_references": [...]
  },
  "chunks": [...]
}
```

## JSON-LD Output Format

```json
{
  "@context": {
    "@vocab": "https://schema.org/",
    "guide": "https://aiframework.dev/ontology#Guide",
    "section": "https://aiframework.dev/ontology#Section",
    "concept": "https://aiframework.dev/ontology#Concept",
    "contains": "https://aiframework.dev/ontology#contains",
    "references": "https://aiframework.dev/ontology#references"
  },
  "@type": "guide:TechnicalGuide",
  "@id": "https://aiframework.dev/guides/memory-architecture-guide",
  "name": "Memory Architecture Guide for AI Agents",
  "description": "Implementing long-term memory systems...",
  "author": {"@type": "Organization", "name": "AI Framework Team"},
  "datePublished": "2025-11-27",
  "educationalLevel": "advanced",
  "about": [
    {"@type": "concept:Concept", "name": "Memory Systems"},
    {"@type": "concept:Technology", "name": "Vector Store"}
  ],
  "hasPart": [
    {
      "@type": "section:Section",
      "@id": "#overview",
      "name": "Overview",
      "text": "..."
    }
  ]
}
```

## Helper Functions

### generate_index

Creates a master index of all guides:

```python
from build.src.transformer import generate_index

generate_index(guides, "ai-ready/json/index.json")
```

Output structure:
```json
{
  "metadata": {
    "version": "1.0.0",
    "generated_at": "2025-11-27T12:00:00Z",
    "guide_count": 23,
    "total_word_count": 76759
  },
  "guides": [
    {
      "id": "memory-architecture-guide",
      "title": "Memory Architecture Guide",
      "category": "architecture",
      "word_count": 3420
    }
  ],
  "categories": {
    "architecture": 8,
    "implementation": 7,
    "operations": 4,
    "security": 2,
    "integration": 2
  }
}
```

### generate_code_collection

Extracts all code examples into a single collection:

```python
from build.src.transformer import generate_code_collection

generate_code_collection(guides, "ai-ready/json/collections/all-code-examples.json")
```

## Usage in Build Process

```python
from build.src.parser import MarkdownParser
from build.src.transformer import JSONTransformer, YAMLTransformer, JSONLDTransformer

parser = MarkdownParser()
json_t = JSONTransformer()
yaml_t = YAMLTransformer()
jsonld_t = JSONLDTransformer()

for md_file in markdown_files:
    doc = parser.parse_file(md_file)
    guide = json_t.transform(doc)

    # Save in all formats
    guide_id = guide.metadata.id
    json_t.save(doc, f"ai-ready/json/guides/{guide_id}.json")
    yaml_t.save(doc, f"ai-ready/yaml/guides/{guide_id}.yaml")
    jsonld_t.save(doc, f"ai-ready/jsonld/guides/{guide_id}.jsonld")
```
