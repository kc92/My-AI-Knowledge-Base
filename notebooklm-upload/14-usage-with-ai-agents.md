---
id: 14-usage-with-ai-agents
title: Using This System with AI Agents
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  tech_stack:
  - anthropic
  - python
  - rag
  maturity_level: advanced
  use_cases:
  - '#3'
  - Session
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- '#3'
- Session
dependencies: []
related_patterns:
- rag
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
last_updated: '2025-12-04T20:49:02.137693'
---

# Using This System with AI Agents

## Overview

This document explains how to effectively use the AI Framework Builder outputs when working with AI assistants like Claude, ChatGPT, or other LLMs.

## The Core Problem

When working with AI assistants on large documentation:

| Problem | Impact |
|---------|--------|
| Context window limits | Can't fit 76K+ words in one prompt |
| No structure | AI parses markdown on-the-fly, missing relationships |
| No relevance filtering | Everything seems equally important |
| No cross-references | AI doesn't know Guide A relates to Guide B |
| Repeated re-parsing | Every conversation starts fresh |

## How This System Helps

### Pre-Structured Data

Instead of raw markdown, you provide structured JSON:

```json
{
  "metadata": {
    "id": "memory-architecture-guide",
    "title": "Memory Architecture Guide",
    "category": "architecture",
    "tags": ["memory", "RAG", "persistence"]
  },
  "structure": {
    "sections": [...]
  },
  "content": {
    "code_examples": [...],
    "internal_links": [...]
  }
}
```

The AI immediately knows metadata, structure, and relationships.

### Semantic Chunks for RAG

Instead of entire documents, retrieve relevant 400-800 token chunks:

```
Query: "How do I implement memory?"
Retrieved: 3 relevant chunks (~1,200 tokens)
vs
Full docs: 76,000+ tokens
```

### Search for Targeted Retrieval

```bash
python -m build.cli search "agent memory patterns"
```

Returns ranked results the AI can use directly.

### Knowledge Graph for Complex Questions

Multi-hop reasoning across concepts:

```
Query: "How do embeddings relate to memory systems?"

Graph path:
embeddings → vector-store → memory-architecture-guide
```

## Usage Patterns

### Pattern 1: Direct Context Injection

1. Share the index with the AI
2. AI identifies relevant guides
3. You provide specific guide content

```
You: Here's my documentation index: [paste index.json]
     I need help with RAG. Which guides should I read?

AI: Based on the index, I recommend:
    1. rag-implementation-guide (3,200 words)
    2. context-engineering-summary (2,100 words)

    Would you like the full content?

You: [paste rag-implementation-guide.json]

AI: [Provides specific, sourced recommendations]
```

### Pattern 2: RAG-Style Retrieval

1. Run search before asking
2. Paste search results
3. AI interprets with context

```bash
# Run this first
python -m build.cli search "agent memory patterns" --limit 5
```

```
You: Search results for "agent memory patterns":
     [paste results]

     Based on these results, explain the main patterns.

AI: Based on the search results:
    1. Short-term memory (score 12.4)...
    2. Long-term memory (score 11.8)...
    3. Session state (score 10.2)...
```

### Pattern 3: Graph-Guided Exploration

1. Run graph query
2. Share reasoning paths
3. AI follows connections

```bash
python -m build.cli graph-query "RAG with embeddings" --max-hops 2
```

```
You: Graph query results:
     [paste results]

     Explain how these concepts connect.

AI: The knowledge graph shows:
    - RAG references embeddings (tightly coupled)
    - Both connect to rag-implementation-guide
    - Embeddings links to memory via vector stores
```

### Pattern 4: RAG Prompt Generation

1. Generate assembled prompt
2. Use directly with AI

```bash
python -m build.cli rag-prompt "How do I implement memory?" --max-tokens 2000
```

The output includes:
- System prompt with instructions
- Formatted context block
- Source attributions

### Pattern 5: MCP Integration (Best)

With Claude Desktop + MCP server, AI calls tools directly:

```
You: "How should I implement caching?"

Claude: [Calls search_docs("caching implementation")]
        [Calls get_guide("production-operations-guide")]

        Based on your documentation...
```

## What AI Gets From This

### Without System

```
AI capabilities:
├── General AI/ML knowledge
├── Common patterns from training
└── Must parse your content on-the-fly
```

### With System

```
AI capabilities:
├── Your specific guides (23 files)
├── Exact section citations (guide:section)
├── Relationship awareness via graph
├── 146 entities in your framework
├── Your actual code examples
└── Relevance-ranked retrieval
```

## Benefits

| Aspect | Without System | With System |
|--------|----------------|-------------|
| Knowledge | General | Your specific docs |
| Answers | Generic | Cited with sources |
| Context use | 76K+ tokens | 500-2K tokens |
| Relationships | None | Graph-based |
| Traceability | Can't verify | Exact section IDs |
| Code examples | Generic | Your implementations |

## Limitations

Even with this system, AI still:
- Cannot automatically access your files (you paste content)
- Doesn't remember across conversations
- Can't run CLI commands (you run, paste results)
- Can't update documentation (suggests edits)

## Ideal Workflow

```
┌─────────────────────────────────────┐
│              YOU                     │
│  1. Have a question                  │
│  2. Run appropriate CLI command      │
│  3. Paste results to AI              │
│  4. Optionally provide more context  │
└─────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────┐
│               AI                     │
│  1. Interpret structured results     │
│  2. Understand scores & rankings     │
│  3. See relationships from graph     │
│  4. Cite specific sources            │
│  5. Provide accurate answers         │
└─────────────────────────────────────┘
```

## Example Session

```
You: I need to implement memory for my AI agent. Here are my search results:
     [paste: python -m build.cli search "implement memory agent"]

AI: Based on the search results, I found 3 relevant guides:

    1. memory-architecture-guide (score: 14.2)
       Covers the core memory patterns

    2. long-running-agent-harness-guide (score: 11.8)
       Covers session state persistence

    3. rag-implementation-guide (score: 9.4)
       Covers vector store integration

    Would you like me to explain the memory architecture approach?

You: Yes, show me memory-architecture-guide
     [paste: guide JSON content]

AI: Based on the memory-architecture-guide, here's how to implement memory:

    ## Memory Types (Section: memory-types)

    Your framework defines 3 types:
    1. Short-term memory - session context
    2. Long-term memory - vector store
    3. Episodic memory - event sequences

    ## Implementation (Section: implementation)

    ```python
    # From your guide's code example #3
    class MemoryManager:
        def __init__(self):
            self.short_term = ShortTermMemory()
            self.long_term = VectorStore()
    ```

    Want me to show the related guides for vector store setup?
```

## Summary

This system transforms your documentation from passive files into an active knowledge base that AI agents can:

1. **Search** - Find exactly what's relevant
2. **Navigate** - Follow relationships
3. **Retrieve** - Get right-sized chunks
4. **Reason** - Use graph structure
5. **Cite** - Reference specific sources

The AI doesn't just read your docs - it understands structure, relationships, and can surgically extract what it needs.
