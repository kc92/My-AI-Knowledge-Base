"""
MCP (Model Context Protocol) Server for AI Framework Knowledge Base.

Provides standardized AI access to the documentation through:
- Tools: search, query, graph_query
- Resources: guides, entities, graph
- Prompts: rag_prompt, concept_explanation
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

# Check for MCP SDK availability
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        Tool,
        Resource,
        Prompt,
        PromptMessage,
        TextContent,
        EmbeddedResource,
        PromptArgument,
    )
    HAS_MCP = True
except ImportError:
    HAS_MCP = False

from build.src.search import BM25Index
from build.src.meta_tools.project_analyzer import ProjectAnalyzer
from build.src.meta_tools.best_practices_checker import BestPracticesChecker
from build.src.meta_tools.pattern_matcher import PatternMatcher
from build.src.pattern_templates import PatternTemplate, TemplateGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai-framework-mcp")


# =============================================================================
# Server Configuration
# =============================================================================


class MCPServerConfig:
    """Configuration for the MCP server."""

    def __init__(
        self,
        output_dir: Path | str = "ai-ready",
        name: str = "ai-framework-kb",
        version: str = "1.0.0",
    ) -> None:
        self.output_dir = Path(output_dir)
        self.name = name
        self.version = version

        # Paths
        self.guides_dir = self.output_dir / "json" / "guides"
        self.index_path = self.output_dir / "json" / "index.json"
        self.search_index_path = self.output_dir / "search" / "bm25-index.json"
        self.entities_path = self.output_dir / "graph" / "entities.json"
        self.graph_path = self.output_dir / "graph" / "knowledge-graph.json"
        self.link_graph_path = self.output_dir / "graph" / "link-graph.json"


# =============================================================================
# MCP Server Implementation
# =============================================================================


class AIFrameworkMCPServer:
    """
    MCP Server for AI Framework Knowledge Base.

    Exposes the documentation through the Model Context Protocol,
    enabling AI assistants to query and retrieve information.
    """

    def __init__(self, config: MCPServerConfig) -> None:
        """Initialize the MCP server."""
        self.config = config
        self._search_index: BM25Index | None = None
        self._guides_cache: dict[str, dict[str, Any]] = {}
        self._entities_cache: dict[str, Any] = {}
        self._graph_cache: dict[str, Any] = {}

        # Initialize meta-tools
        self.project_analyzer = ProjectAnalyzer()
        self.best_practices_checker = BestPracticesChecker()
        self._pattern_matcher: PatternMatcher | None = None
        self._template_generator = TemplateGenerator()

    def _load_search_index(self) -> BM25Index | None:
        """Load the search index lazily."""
        if self._search_index is None and self.config.search_index_path.exists():
            self._search_index = BM25Index.load(str(self.config.search_index_path))
        return self._search_index

    def _load_guide(self, guide_id: str) -> dict[str, Any] | None:
        """Load a guide by ID."""
        if guide_id in self._guides_cache:
            return self._guides_cache[guide_id]

        guide_path = self.config.guides_dir / f"{guide_id}.json"
        if guide_path.exists():
            guide = json.loads(guide_path.read_text(encoding="utf-8"))
            self._guides_cache[guide_id] = guide
            return guide

        return None

    def _load_entities(self) -> dict[str, Any]:
        """Load entities index."""
        if not self._entities_cache and self.config.entities_path.exists():
            self._entities_cache = json.loads(
                self.config.entities_path.read_text(encoding="utf-8")
            )
        return self._entities_cache

    def _load_graph(self) -> dict[str, Any]:
        """Load knowledge graph."""
        if not self._graph_cache and self.config.graph_path.exists():
            self._graph_cache = json.loads(
                self.config.graph_path.read_text(encoding="utf-8")
            )
        return self._graph_cache

    # -------------------------------------------------------------------------
    # Tool Implementations
    # -------------------------------------------------------------------------

    async def search_docs(
        self,
        query: str,
        limit: int = 5,
        category: str | None = None,
    ) -> dict[str, Any]:
        """
        Search the documentation knowledge base.

        Args:
            query: Search query
            limit: Maximum results
            category: Filter by category

        Returns:
            Search results
        """
        search_index = self._load_search_index()
        if not search_index:
            return {"error": "Search index not available"}

        filters = {}
        if category:
            filters["category"] = category

        results = search_index.search(query, filters=filters, limit=limit)

        return {
            "query": query,
            "total_results": results.total_results,
            "results": [
                {
                    "guide_id": r.guide_id,
                    "title": r.title,
                    "section": r.section,
                    "score": round(r.score, 3),
                    "preview": r.content_preview[:200],
                }
                for r in results.results
            ],
        }

    async def get_guide(
        self,
        guide_id: str,
        include_content: bool = True,
    ) -> dict[str, Any]:
        """
        Get a specific guide by ID.

        Args:
            guide_id: Guide identifier
            include_content: Include full content

        Returns:
            Guide data
        """
        guide = self._load_guide(guide_id)
        if not guide:
            return {"error": f"Guide not found: {guide_id}"}

        result = {
            "id": guide["metadata"]["id"],
            "title": guide["metadata"]["title"],
            "category": guide["metadata"].get("category", ""),
            "difficulty": guide["metadata"].get("difficulty", ""),
            "word_count": guide["metadata"].get("word_count", 0),
            "tags": guide["metadata"].get("tags", []),
            "sections": [
                {
                    "heading": s.get("heading", ""),
                    "level": s.get("level", 1),
                }
                for s in guide.get("structure", {}).get("sections", [])
            ],
        }

        if include_content:
            result["content"] = {
                "sections": [
                    {
                        "heading": s.get("heading", ""),
                        "content": s.get("content", ""),
                    }
                    for s in guide.get("structure", {}).get("sections", [])
                ],
            }

        return result

    async def list_guides(
        self,
        category: str | None = None,
    ) -> dict[str, Any]:
        """
        List all available guides.

        Args:
            category: Filter by category

        Returns:
            List of guides
        """
        guides: list[dict[str, Any]] = []

        for guide_path in self.config.guides_dir.glob("*.json"):
            guide = self._load_guide(guide_path.stem)
            if guide:
                if category and guide["metadata"].get("category") != category:
                    continue

                guides.append({
                    "id": guide["metadata"]["id"],
                    "title": guide["metadata"]["title"],
                    "category": guide["metadata"].get("category", ""),
                })

        return {
            "count": len(guides),
            "guides": guides,
        }

    async def get_entities(
        self,
        entity_type: str | None = None,
        limit: int = 20,
    ) -> dict[str, Any]:
        """
        Get extracted entities.

        Args:
            entity_type: Filter by type (technology, concept, pattern)
            limit: Maximum results

        Returns:
            Entity list
        """
        entities = self._load_entities()
        if not entities:
            return {"error": "Entities not available"}

        if entity_type:
            entity_list = entities.get("by_type", {}).get(entity_type, [])
        else:
            entity_list = entities.get("entities", [])

        return {
            "count": len(entity_list[:limit]),
            "entities": [
                {
                    "name": e["name"],
                    "type": e.get("type", ""),
                    "mentions": e.get("total_mentions", 0),
                    "guides": len(e.get("guides", [])),
                }
                for e in entity_list[:limit]
            ],
        }

    async def graph_query(
        self,
        query: str,
        max_hops: int = 2,
    ) -> dict[str, Any]:
        """
        Query the knowledge graph with multi-hop reasoning.

        Args:
            query: Search query
            max_hops: Maximum reasoning hops

        Returns:
            Graph query results
        """
        try:
            from build.src.graph import load_graph, GraphRetriever

            if not self.config.graph_path.exists():
                return {"error": "Knowledge graph not available"}

            graph = load_graph(self.config.graph_path)
            retriever = GraphRetriever(graph)

            result = retriever.multi_hop_query(query, max_hops=max_hops)

            return {
                "query": query,
                "concepts_found": result["concepts_found"],
                "reasoning_paths": result["paths"][:5],
                "related_guides": result["related_guides"][:10],
            }

        except ImportError:
            return {"error": "Graph module not available"}

    async def get_related(
        self,
        guide_id: str,
        limit: int = 5,
    ) -> dict[str, Any]:
        """
        Get guides related to a given guide.

        Args:
            guide_id: Source guide ID
            limit: Maximum results

        Returns:
            Related guides
        """
        try:
            from build.src.graph import load_graph, GraphRetriever

            if not self.config.graph_path.exists():
                return {"error": "Knowledge graph not available"}

            graph = load_graph(self.config.graph_path)
            retriever = GraphRetriever(graph)

            related = retriever.get_related_guides(guide_id, max_results=limit)

            return {
                "guide_id": guide_id,
                "related": [
                    {"id": r_id, "relevance": round(score, 3)}
                    for r_id, score in related
                ],
            }

        except ImportError:
            return {"error": "Graph module not available"}

    # -------------------------------------------------------------------------
    # Server Setup (MCP SDK)
    # -------------------------------------------------------------------------

    def create_server(self) -> "Server":
        """Create and configure the MCP server."""
        if not HAS_MCP:
            raise ImportError(
                "MCP SDK not installed. Install with: pip install mcp"
            )

        server = Server(self.config.name)

        # Register tools
        @server.list_tools()
        async def list_tools() -> list[Tool]:
            return [
                Tool(
                    name="search_docs",
                    description="Search the AI Framework documentation for relevant guides and sections",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query",
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum results (default: 5)",
                                "default": 5,
                            },
                            "category": {
                                "type": "string",
                                "description": "Filter by category",
                            },
                        },
                        "required": ["query"],
                    },
                ),
                Tool(
                    name="get_guide",
                    description="Get detailed information about a specific guide",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "guide_id": {
                                "type": "string",
                                "description": "Guide identifier",
                            },
                            "include_content": {
                                "type": "boolean",
                                "description": "Include full content",
                                "default": True,
                            },
                        },
                        "required": ["guide_id"],
                    },
                ),
                Tool(
                    name="list_guides",
                    description="List all available guides in the knowledge base",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "category": {
                                "type": "string",
                                "description": "Filter by category",
                            },
                        },
                    },
                ),
                Tool(
                    name="get_entities",
                    description="Get extracted entities (technologies, concepts, patterns)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "entity_type": {
                                "type": "string",
                                "description": "Filter by type",
                                "enum": ["technology", "concept", "pattern"],
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum results",
                                "default": 20,
                            },
                        },
                    },
                ),
                Tool(
                    name="graph_query",
                    description="Query the knowledge graph with multi-hop reasoning",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query",
                            },
                            "max_hops": {
                                "type": "integer",
                                "description": "Maximum reasoning hops",
                                "default": 2,
                            },
                        },
                        "required": ["query"],
                    },
                ),
                Tool(
                    name="get_related",
                    description="Find guides related to a given guide",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "guide_id": {
                                "type": "string",
                                "description": "Source guide ID",
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum results",
                                "default": 5,
                            },
                        },
                        "required": ["guide_id"],
                    },
                ),
                Tool(
                    name="analyze_project",
                    description="Analyze an external project to detect patterns and assess quality",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "project_path": {
                                "type": "string",
                                "description": "Path to project directory",
                            },
                        },
                        "required": ["project_path"],
                    },
                ),
                Tool(
                    name="check_best_practices",
                    description="Check a project against best practices checklists",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "project_path": {
                                "type": "string",
                                "description": "Path to project directory",
                            },
                            "checklists": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Specific checklists to run (default: all)",
                            },
                        },
                        "required": ["project_path"],
                    },
                ),
                Tool(
                    name="recommend_patterns",
                    description="Recommend patterns for improving a project",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "project_path": {
                                "type": "string",
                                "description": "Path to project directory",
                            },
                            "max_recommendations": {
                                "type": "integer",
                                "description": "Maximum number of recommendations",
                                "default": 10,
                            },
                        },
                        "required": ["project_path"],
                    },
                ),
                Tool(
                    name="generate_implementation",
                    description="Generate implementation code for a pattern",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "pattern_id": {
                                "type": "string",
                                "description": "Pattern ID (e.g., 22-prompt-chaining)",
                            },
                            "framework": {
                                "type": "string",
                                "description": "Target framework",
                                "enum": ["langchain", "langgraph", "pydantic_ai", "crewai"],
                                "default": "langchain",
                            },
                            "project_name": {
                                "type": "string",
                                "description": "Project name for code generation",
                                "default": "MyProject",
                            },
                        },
                        "required": ["pattern_id"],
                    },
                ),
                Tool(
                    name="scaffold_improvements",
                    description="Generate complete scaffolding for multiple recommended improvements",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "project_path": {
                                "type": "string",
                                "description": "Path to project directory",
                            },
                            "pattern_ids": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of pattern IDs to implement",
                            },
                            "framework": {
                                "type": "string",
                                "description": "Target framework",
                                "enum": ["langchain", "langgraph", "pydantic_ai", "crewai"],
                            },
                        },
                        "required": ["project_path", "pattern_ids"],
                    },
                ),
            ]

        @server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            if name == "search_docs":
                result = await self.search_docs(
                    query=arguments["query"],
                    limit=arguments.get("limit", 5),
                    category=arguments.get("category"),
                )
            elif name == "get_guide":
                result = await self.get_guide(
                    guide_id=arguments["guide_id"],
                    include_content=arguments.get("include_content", True),
                )
            elif name == "list_guides":
                result = await self.list_guides(
                    category=arguments.get("category"),
                )
            elif name == "get_entities":
                result = await self.get_entities(
                    entity_type=arguments.get("entity_type"),
                    limit=arguments.get("limit", 20),
                )
            elif name == "graph_query":
                result = await self.graph_query(
                    query=arguments["query"],
                    max_hops=arguments.get("max_hops", 2),
                )
            elif name == "get_related":
                result = await self.get_related(
                    guide_id=arguments["guide_id"],
                    limit=arguments.get("limit", 5),
                )
            elif name == "analyze_project":
                result = await self.analyze_project(
                    project_path=arguments["project_path"],
                )
            elif name == "check_best_practices":
                result = await self.check_best_practices(
                    project_path=arguments["project_path"],
                    checklists=arguments.get("checklists"),
                )
            elif name == "recommend_patterns":
                result = await self.recommend_patterns(
                    project_path=arguments["project_path"],
                    max_recommendations=arguments.get("max_recommendations", 10),
                )
            elif name == "generate_implementation":
                result = await self.generate_implementation(
                    pattern_id=arguments["pattern_id"],
                    framework=arguments.get("framework", "langchain"),
                    project_name=arguments.get("project_name", "MyProject"),
                )
            elif name == "scaffold_improvements":
                result = await self.scaffold_improvements(
                    project_path=arguments["project_path"],
                    pattern_ids=arguments["pattern_ids"],
                    framework=arguments.get("framework"),
                )
            else:
                result = {"error": f"Unknown tool: {name}"}

            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2, ensure_ascii=False),
            )]

        # Register resources
        @server.list_resources()
        async def list_resources() -> list[Resource]:
            resources = []

            # Add guide index
            if self.config.index_path.exists():
                resources.append(Resource(
                    uri="kb://index",
                    name="Guide Index",
                    description="Index of all guides in the knowledge base",
                    mimeType="application/json",
                ))

            # Add entities
            if self.config.entities_path.exists():
                resources.append(Resource(
                    uri="kb://entities",
                    name="Entities",
                    description="Extracted entities (technologies, concepts, patterns)",
                    mimeType="application/json",
                ))

            # Add individual guides
            for guide_path in self.config.guides_dir.glob("*.json"):
                guide_id = guide_path.stem
                resources.append(Resource(
                    uri=f"kb://guides/{guide_id}",
                    name=guide_id,
                    description=f"Guide: {guide_id}",
                    mimeType="application/json",
                ))

            return resources

        @server.read_resource()
        async def read_resource(uri: str) -> str:
            if uri == "kb://index":
                return self.config.index_path.read_text(encoding="utf-8")
            elif uri == "kb://entities":
                return self.config.entities_path.read_text(encoding="utf-8")
            elif uri.startswith("kb://guides/"):
                guide_id = uri.replace("kb://guides/", "")
                guide = self._load_guide(guide_id)
                if guide:
                    return json.dumps(guide, indent=2, ensure_ascii=False)
                return json.dumps({"error": f"Guide not found: {guide_id}"})
            else:
                return json.dumps({"error": f"Unknown resource: {uri}"})

        # Register prompts
        @server.list_prompts()
        async def list_prompts() -> list[Prompt]:
            return [
                Prompt(
                    name="rag_prompt",
                    description="Generate a RAG prompt with relevant context from the knowledge base",
                    arguments=[
                        PromptArgument(
                            name="query",
                            description="The user's question",
                            required=True,
                        ),
                    ],
                ),
                Prompt(
                    name="concept_explanation",
                    description="Explain a concept using knowledge base documentation",
                    arguments=[
                        PromptArgument(
                            name="concept",
                            description="The concept to explain",
                            required=True,
                        ),
                    ],
                ),
            ]

        @server.get_prompt()
        async def get_prompt(
            name: str,
            arguments: dict[str, str] | None = None,
        ) -> list[PromptMessage]:
            arguments = arguments or {}

            if name == "rag_prompt":
                query = arguments.get("query", "")
                search_result = await self.search_docs(query, limit=5)

                context_parts = ["# Relevant Documentation\n"]
                for i, result in enumerate(search_result.get("results", []), 1):
                    context_parts.append(f"## [{i}] {result['title']}")
                    context_parts.append(f"*Source: {result['guide_id']}*\n")
                    context_parts.append(result["preview"])
                    context_parts.append("")

                context = "\n".join(context_parts)

                return [
                    PromptMessage(
                        role="user",
                        content=TextContent(
                            type="text",
                            text=f"""Using the following documentation, answer this question: {query}

{context}

Please provide a detailed answer based on the documentation above.""",
                        ),
                    ),
                ]

            elif name == "concept_explanation":
                concept = arguments.get("concept", "")
                graph_result = await self.graph_query(concept, max_hops=2)

                related_guides = graph_result.get("related_guides", [])
                concepts_found = graph_result.get("concepts_found", [])

                return [
                    PromptMessage(
                        role="user",
                        content=TextContent(
                            type="text",
                            text=f"""Explain the concept "{concept}" based on the AI Framework documentation.

Related concepts found: {', '.join(concepts_found) if concepts_found else 'None'}

Related guides:
{chr(10).join(f"- {g['title']}" for g in related_guides[:5]) if related_guides else "None found"}

Please provide a comprehensive explanation of this concept, including:
1. What it is
2. Why it's important
3. How it's used in practice
4. Any related concepts or technologies""",
                        ),
                    ),
                ]

            return []

        return server

    # =========================================================================
    # Meta-Tools Methods
    # =========================================================================

    async def analyze_project(self, project_path: str) -> dict[str, Any]:
        """Analyze an external project."""
        try:
            project = Path(project_path)
            if not project.exists():
                return {"error": f"Project path does not exist: {project_path}"}

            report = await self.project_analyzer.analyze_project(project)

            return {
                "project_path": str(project),
                "project_type": report.project_type,
                "overall_score": report.overall_score,
                "structure": {
                    "total_files": report.structure.total_files,
                    "python_files": report.structure.python_files,
                    "has_tests": report.structure.has_tests,
                    "has_docker": report.structure.has_dockerfile,
                    "has_cicd": report.structure.has_cicd,
                },
                "tech_stack": {
                    "languages": report.tech_stack.languages,
                    "frameworks": report.tech_stack.frameworks,
                    "detected_framework": report.tech_stack.detected_framework,
                },
                "detected_patterns": [
                    {
                        "pattern_id": p.pattern_id,
                        "pattern_name": p.pattern_name,
                        "confidence": p.confidence,
                        "evidence": p.evidence[:3],
                    }
                    for p in report.detected_patterns if p.detected
                ],
                "missing_patterns": report.missing_patterns,
                "recommendations": report.recommendations,
            }
        except Exception as e:
            logger.error(f"Error analyzing project: {e}")
            return {"error": str(e)}

    async def check_best_practices(
        self,
        project_path: str,
        checklists: list[str] | None = None
    ) -> dict[str, Any]:
        """Check project against best practices."""
        try:
            project = Path(project_path)
            if not project.exists():
                return {"error": f"Project path does not exist: {project_path}"}

            report = await self.best_practices_checker.check_project(project, checklists)

            # Get auto-fixable issues
            auto_fixable = self.best_practices_checker.get_auto_fixable_issues(report)
            critical = self.best_practices_checker.get_critical_issues(report)

            return {
                "summary": {
                    "total_checks": report.total_checks,
                    "passed": report.passed,
                    "failed": report.failed,
                    "warnings": report.warnings,
                    "critical_issues": report.critical_issues,
                    "high_issues": report.high_issues,
                    "auto_fixable_count": report.auto_fixable_count,
                },
                "critical_issues": [
                    {
                        "check_id": c.check_id,
                        "check_name": c.check_name,
                        "description": c.description,
                        "fix_suggestion": c.fix_suggestion,
                    }
                    for c in critical
                ],
                "auto_fixable_issues": [
                    {
                        "check_id": i.check_id,
                        "check_name": i.check_name,
                        "severity": i.severity,
                        "fix_suggestion": i.fix_suggestion,
                    }
                    for i in auto_fixable[:10]
                ],
                "fix_commands": self.best_practices_checker.generate_fix_commands(report),
            }
        except Exception as e:
            logger.error(f"Error checking best practices: {e}")
            return {"error": str(e)}

    async def recommend_patterns(
        self,
        project_path: str,
        max_recommendations: int = 10
    ) -> dict[str, Any]:
        """Recommend patterns for a project."""
        try:
            project = Path(project_path)
            if not project.exists():
                return {"error": f"Project path does not exist: {project_path}"}

            # First analyze the project
            analysis_report = await self.project_analyzer.analyze_project(project)

            # Load patterns
            patterns = self._load_patterns()
            if not patterns:
                return {"error": "No pattern templates available"}

            # Get matcher
            if self._pattern_matcher is None:
                self._pattern_matcher = PatternMatcher(patterns)

            # Get recommendations
            improvement_report = self._pattern_matcher.recommend_patterns(
                analysis_report,
                max_recommendations=max_recommendations
            )

            return {
                "current_score": improvement_report.current_score,
                "potential_score": improvement_report.potential_score,
                "estimated_effort": improvement_report.estimated_total_effort,
                "quick_wins": [
                    {
                        "pattern_id": r.pattern_id,
                        "pattern_name": r.pattern_name,
                        "priority_score": r.priority_score,
                        "impact": r.impact_score,
                        "effort": r.effort_score,
                        "reasoning": r.decision_result.reasoning[:2],
                    }
                    for r in improvement_report.quick_wins
                ],
                "high_impact": [
                    {
                        "pattern_id": r.pattern_id,
                        "pattern_name": r.pattern_name,
                        "priority_score": r.priority_score,
                        "impact": r.impact_score,
                        "effort": r.effort_score,
                    }
                    for r in improvement_report.high_impact
                ],
                "improvement_plan": [
                    {
                        "priority": plan.priority,
                        "pattern_id": plan.pattern_id,
                        "pattern_name": plan.pattern_name,
                        "effort": plan.estimated_effort,
                        "impact": plan.expected_impact,
                        "steps": plan.implementation_steps[:5],
                    }
                    for plan in improvement_report.improvement_plan
                ],
            }
        except Exception as e:
            logger.error(f"Error recommending patterns: {e}")
            return {"error": str(e)}

    async def generate_implementation(
        self,
        pattern_id: str,
        framework: str = "langchain",
        project_name: str = "MyProject"
    ) -> dict[str, Any]:
        """Generate implementation code for a pattern."""
        try:
            # Load pattern template
            template_file = Path(f"templates/extracted/{pattern_id}-template.json")
            if not template_file.exists():
                return {"error": f"Pattern template not found: {pattern_id}"}

            with open(template_file, encoding='utf-8') as f:
                template_data = json.load(f)

            pattern = PatternTemplate(**template_data)
            context = {"project_name": project_name}

            # Generate code
            if framework == "langchain":
                code = self._template_generator.generate_langchain_code(pattern, context)
            elif framework == "langgraph":
                code = self._template_generator.generate_langgraph_code(pattern, context)
            elif framework == "pydantic_ai":
                code = self._template_generator.generate_pydantic_ai_code(pattern, context)
            elif framework == "crewai":
                code = self._template_generator.generate_crewai_code(pattern, context)
            else:
                return {"error": f"Unknown framework: {framework}"}

            return {
                "pattern_id": pattern_id,
                "pattern_name": pattern.name,
                "framework": framework,
                "code": code,
                "setup_requirements": pattern.setup_requirements,
                "complexity": pattern.complexity,
            }
        except Exception as e:
            logger.error(f"Error generating implementation: {e}")
            return {"error": str(e)}

    async def scaffold_improvements(
        self,
        project_path: str,
        pattern_ids: list[str],
        framework: str | None = None
    ) -> dict[str, Any]:
        """Generate complete scaffolding for multiple patterns."""
        try:
            project = Path(project_path)
            if not project.exists():
                return {"error": f"Project path does not exist: {project_path}"}

            # Auto-detect framework if not specified
            if framework is None:
                analysis_report = await self.project_analyzer.analyze_project(project)
                framework = analysis_report.tech_stack.detected_framework or "langchain"

            # Generate code for each pattern
            implementations = []
            for pattern_id in pattern_ids:
                result = await self.generate_implementation(
                    pattern_id=pattern_id,
                    framework=framework,
                    project_name=project.name
                )
                if "error" not in result:
                    implementations.append(result)

            return {
                "project_path": str(project),
                "framework": framework,
                "total_patterns": len(pattern_ids),
                "generated": len(implementations),
                "implementations": implementations,
            }
        except Exception as e:
            logger.error(f"Error scaffolding improvements: {e}")
            return {"error": str(e)}

    def _load_patterns(self) -> dict[str, PatternTemplate]:
        """Load pattern templates."""
        patterns = {}
        template_dir = Path("templates/extracted")

        if not template_dir.exists():
            return patterns

        for template_file in template_dir.glob("*-template.json"):
            try:
                with open(template_file, encoding='utf-8') as f:
                    data = json.load(f)
                    pattern = PatternTemplate(**data)
                    patterns[pattern.id] = pattern
            except Exception as e:
                logger.error(f"Error loading pattern {template_file}: {e}")

        return patterns

    async def run(self) -> None:
        """Run the MCP server."""
        if not HAS_MCP:
            raise ImportError(
                "MCP SDK not installed. Install with: pip install mcp"
            )

        server = self.create_server()

        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options(),
            )


# =============================================================================
# CLI Entry Point
# =============================================================================


def main() -> None:
    """Run the MCP server."""
    import argparse

    parser = argparse.ArgumentParser(
        description="AI Framework Knowledge Base MCP Server"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="ai-ready",
        help="Output directory with built files",
    )
    args = parser.parse_args()

    config = MCPServerConfig(output_dir=args.output)
    server = AIFrameworkMCPServer(config)

    logger.info(f"Starting MCP server: {config.name}")
    logger.info(f"Output directory: {config.output_dir}")

    asyncio.run(server.run())


if __name__ == "__main__":
    main()
