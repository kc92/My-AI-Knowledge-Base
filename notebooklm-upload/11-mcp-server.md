---
id: 11-mcp-server
title: MCP Server (build/mcp_server.py)
category: comprehensive_guide
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  tech_stack:
  - anthropic
  - python
  - rag
  maturity_level: beginner
  use_cases:
  - '**'
  - output:**
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - 'Add to your MCP client configuration:'
  - '```python'
implementation_complexity: low
best_for:
- '**'
- output:**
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
- agent
- prompt
last_updated: '2025-12-04T20:49:02.090210'
---

# MCP Server (build/mcp_server.py)

## Purpose

Implement a Model Context Protocol (MCP) server that provides standardized AI access to the documentation knowledge base through tools, resources, and prompts.

## What is MCP?

Model Context Protocol (MCP) is a standard for AI tool integration developed by Anthropic. It allows AI assistants like Claude to:
- Call tools to perform actions
- Access resources (files, data)
- Use predefined prompts

## Server Configuration

```python
class MCPServerConfig:
    def __init__(
        self,
        output_dir: Path = "ai-ready",
        name: str = "ai-framework-kb",
        version: str = "1.0.0",
    ):
        self.output_dir = Path(output_dir)
        self.name = name
        self.version = version

        # Paths to generated outputs
        self.guides_dir = self.output_dir / "json" / "guides"
        self.index_path = self.output_dir / "json" / "index.json"
        self.search_index_path = self.output_dir / "search" / "bm25-index.json"
        self.entities_path = self.output_dir / "graph" / "entities.json"
        self.graph_path = self.output_dir / "graph" / "knowledge-graph.json"
```

## Available Tools

### search_docs

Search the documentation knowledge base.

```json
{
  "name": "search_docs",
  "description": "Search the AI Framework documentation for relevant guides and sections",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {"type": "string", "description": "Search query"},
      "limit": {"type": "integer", "default": 5},
      "category": {"type": "string", "description": "Filter by category"}
    },
    "required": ["query"]
  }
}
```

**Example:**
```
Tool: search_docs
Input: {"query": "RAG implementation", "limit": 5}
Output: {
  "query": "RAG implementation",
  "total_results": 111,
  "results": [
    {"guide_id": "rag-implementation-guide", "title": "RAG Implementation Guide", "score": 8.893},
    ...
  ]
}
```

### get_guide

Get detailed information about a specific guide.

```json
{
  "name": "get_guide",
  "description": "Get detailed information about a specific guide",
  "inputSchema": {
    "type": "object",
    "properties": {
      "guide_id": {"type": "string", "description": "Guide identifier"},
      "include_content": {"type": "boolean", "default": true}
    },
    "required": ["guide_id"]
  }
}
```

### list_guides

List all available guides.

```json
{
  "name": "list_guides",
  "description": "List all available guides in the knowledge base",
  "inputSchema": {
    "type": "object",
    "properties": {
      "category": {"type": "string", "description": "Filter by category"}
    }
  }
}
```

### get_entities

Get extracted entities (technologies, concepts, patterns).

```json
{
  "name": "get_entities",
  "description": "Get extracted entities (technologies, concepts, patterns)",
  "inputSchema": {
    "type": "object",
    "properties": {
      "entity_type": {"type": "string", "enum": ["technology", "concept", "pattern"]},
      "limit": {"type": "integer", "default": 20}
    }
  }
}
```

### graph_query

Query the knowledge graph with multi-hop reasoning.

```json
{
  "name": "graph_query",
  "description": "Query the knowledge graph with multi-hop reasoning",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {"type": "string", "description": "Search query"},
      "max_hops": {"type": "integer", "default": 2}
    },
    "required": ["query"]
  }
}
```

### get_related

Find guides related to a given guide.

```json
{
  "name": "get_related",
  "description": "Find guides related to a given guide",
  "inputSchema": {
    "type": "object",
    "properties": {
      "guide_id": {"type": "string", "description": "Source guide ID"},
      "limit": {"type": "integer", "default": 5}
    },
    "required": ["guide_id"]
  }
}
```

## Available Resources

### kb://index

The master guide index.

```json
{
  "uri": "kb://index",
  "name": "Guide Index",
  "description": "Index of all guides in the knowledge base",
  "mimeType": "application/json"
}
```

### kb://entities

The extracted entities index.

```json
{
  "uri": "kb://entities",
  "name": "Entities",
  "description": "Extracted entities (technologies, concepts, patterns)",
  "mimeType": "application/json"
}
```

### kb://guides/{id}

Individual guide content.

```json
{
  "uri": "kb://guides/memory-architecture-guide",
  "name": "memory-architecture-guide",
  "description": "Guide: memory-architecture-guide",
  "mimeType": "application/json"
}
```

## Available Prompts

### rag_prompt

Generate a RAG prompt with relevant context.

```json
{
  "name": "rag_prompt",
  "description": "Generate a RAG prompt with relevant context from the knowledge base",
  "arguments": [
    {"name": "query", "description": "The user's question", "required": true}
  ]
}
```

**Example output:**
```
Using the following documentation, answer this question: How do I implement memory?

# Relevant Documentation

## [1] Memory Architecture Guide - Overview
*Source: memory-architecture-guide*

Implementing long-term memory systems beyond basic RAG...

## [2] Memory Architecture Guide - Implementation
*Source: memory-architecture-guide*

Combine multiple memory types...

Please provide a detailed answer based on the documentation above.
```

### concept_explanation

Explain a concept using knowledge base documentation.

```json
{
  "name": "concept_explanation",
  "description": "Explain a concept using knowledge base documentation",
  "arguments": [
    {"name": "concept", "description": "The concept to explain", "required": true}
  ]
}
```

## Running the Server

### Command Line

```bash
python -m build.mcp_server --output ai-ready
```

### MCP Configuration

Add to your MCP client configuration:

```json
{
  "mcpServers": {
    "ai-framework-kb": {
      "command": "python",
      "args": ["-m", "build.mcp_server", "--output", "ai-ready"],
      "description": "AI Framework Knowledge Base MCP Server"
    }
  }
}
```

### Claude Desktop Integration

In Claude Desktop settings, add the MCP server configuration. Then Claude can directly call tools:

```
User: "How should I implement caching for my agent?"

Claude: [Internally calls: search_docs("caching agent implementation")]
        [Internally calls: get_guide("production-operations-guide")]

Based on your documentation, caching is covered in the
production-operations-guide. Your framework recommends:

1. Response caching with TTL
2. Embedding cache to avoid recomputation
3. Redis for distributed caching
```

## Server Implementation

```python
class AIFrameworkMCPServer:
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self._search_index = None
        self._guides_cache = {}

    async def search_docs(self, query: str, limit: int = 5, category: str = None):
        search_index = self._load_search_index()
        filters = {"category": category} if category else {}
        results = search_index.search(query, filters=filters, limit=limit)
        return {
            "query": query,
            "total_results": results.total_results,
            "results": [...]
        }

    async def graph_query(self, query: str, max_hops: int = 2):
        from build.src.graph import load_graph, GraphRetriever
        graph = load_graph(self.config.graph_path)
        retriever = GraphRetriever(graph)
        return retriever.multi_hop_query(query, max_hops=max_hops)

    def create_server(self):
        server = Server(self.config.name)

        @server.list_tools()
        async def list_tools():
            return [Tool(...), Tool(...), ...]

        @server.call_tool()
        async def call_tool(name: str, arguments: dict):
            if name == "search_docs":
                result = await self.search_docs(...)
            # ... handle other tools

        return server

    async def run(self):
        server = self.create_server()
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, ...)
```

## Benefits of MCP Integration

| Without MCP | With MCP |
|-------------|----------|
| Manual copy-paste of results | AI calls tools directly |
| User runs searches | AI decides what to search |
| Static context | Dynamic context retrieval |
| Limited interaction | Full tool access |
| One-shot answers | Iterative exploration |

## Dependencies

Requires the MCP SDK:

```bash
pip install mcp
```

Or install with the mcp optional dependency:

```bash
pip install -e ".[mcp]"
```
