"""
Knowledge Graph System for GraphRAG.

Implements a knowledge graph with:
- Entity and relationship extraction
- Multi-hop reasoning
- Graph-based retrieval
- Concept linking across documents
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Iterator

from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class NodeType(str, Enum):
    """Types of nodes in the knowledge graph."""

    GUIDE = "guide"
    SECTION = "section"
    CONCEPT = "concept"
    TECHNOLOGY = "technology"
    PATTERN = "pattern"
    CODE_EXAMPLE = "code_example"
    ENTITY = "entity"


class EdgeType(str, Enum):
    """Types of edges in the knowledge graph."""

    # Document structure
    CONTAINS = "contains"
    PART_OF = "part_of"

    # References
    REFERENCES = "references"
    REFERENCED_BY = "referenced_by"

    # Semantic relationships
    RELATED_TO = "related_to"
    IMPLEMENTS = "implements"
    EXTENDS = "extends"
    USES = "uses"
    DEPENDS_ON = "depends_on"

    # Concept relationships
    IS_A = "is_a"
    HAS_EXAMPLE = "has_example"
    SIMILAR_TO = "similar_to"


class GraphNode(BaseModel):
    """A node in the knowledge graph."""

    id: str
    type: NodeType
    label: str
    properties: dict[str, Any] = Field(default_factory=dict)
    embedding: list[float] | None = None


class GraphEdge(BaseModel):
    """An edge in the knowledge graph."""

    source: str
    target: str
    type: EdgeType
    weight: float = 1.0
    properties: dict[str, Any] = Field(default_factory=dict)


class KnowledgeGraph(BaseModel):
    """Complete knowledge graph structure."""

    nodes: dict[str, GraphNode] = Field(default_factory=dict)
    edges: list[GraphEdge] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def add_node(self, node: GraphNode) -> None:
        """Add a node to the graph."""
        self.nodes[node.id] = node

    def add_edge(self, edge: GraphEdge) -> None:
        """Add an edge to the graph."""
        self.edges.append(edge)

    def get_node(self, node_id: str) -> GraphNode | None:
        """Get a node by ID."""
        return self.nodes.get(node_id)

    def get_neighbors(
        self,
        node_id: str,
        edge_types: list[EdgeType] | None = None,
        direction: str = "both",
    ) -> list[tuple[GraphNode, GraphEdge]]:
        """
        Get neighboring nodes.

        Args:
            node_id: Source node ID
            edge_types: Filter by edge types (None = all)
            direction: 'outgoing', 'incoming', or 'both'

        Returns:
            List of (neighbor_node, edge) tuples
        """
        neighbors: list[tuple[GraphNode, GraphEdge]] = []

        for edge in self.edges:
            if edge_types and edge.type not in edge_types:
                continue

            neighbor_id = None
            if direction in ("outgoing", "both") and edge.source == node_id:
                neighbor_id = edge.target
            elif direction in ("incoming", "both") and edge.target == node_id:
                neighbor_id = edge.source

            if neighbor_id and neighbor_id in self.nodes:
                neighbors.append((self.nodes[neighbor_id], edge))

        return neighbors

    def get_path(
        self,
        start: str,
        end: str,
        max_hops: int = 3,
    ) -> list[list[str]] | None:
        """
        Find paths between two nodes using BFS.

        Args:
            start: Start node ID
            end: End node ID
            max_hops: Maximum path length

        Returns:
            List of paths (each path is a list of node IDs)
        """
        if start not in self.nodes or end not in self.nodes:
            return None

        # Build adjacency list
        adj: dict[str, set[str]] = defaultdict(set)
        for edge in self.edges:
            adj[edge.source].add(edge.target)
            adj[edge.target].add(edge.source)

        # BFS to find all paths
        paths: list[list[str]] = []
        queue: list[tuple[str, list[str]]] = [(start, [start])]
        visited_paths: set[tuple[str, ...]] = set()

        while queue:
            current, path = queue.pop(0)

            if current == end:
                paths.append(path)
                continue

            if len(path) > max_hops:
                continue

            for neighbor in adj[current]:
                if neighbor not in path:  # Avoid cycles
                    new_path = path + [neighbor]
                    path_tuple = tuple(new_path)
                    if path_tuple not in visited_paths:
                        visited_paths.add(path_tuple)
                        queue.append((neighbor, new_path))

        return paths if paths else None

    def subgraph(
        self,
        node_ids: set[str],
        include_edges: bool = True,
    ) -> "KnowledgeGraph":
        """Extract a subgraph containing only the specified nodes."""
        subgraph = KnowledgeGraph()

        for node_id in node_ids:
            if node_id in self.nodes:
                subgraph.add_node(self.nodes[node_id])

        if include_edges:
            for edge in self.edges:
                if edge.source in node_ids and edge.target in node_ids:
                    subgraph.add_edge(edge)

        return subgraph


# =============================================================================
# Graph Builder
# =============================================================================


class KnowledgeGraphBuilder:
    """
    Builds a knowledge graph from transformed guides.

    Extracts:
    - Document structure (guides -> sections)
    - Cross-references between documents
    - Concepts and their relationships
    - Technology mentions and usage patterns
    """

    # Concept patterns for extraction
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

    # Technology patterns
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

    def __init__(self) -> None:
        """Initialize the graph builder."""
        self._graph = KnowledgeGraph()
        self._concept_nodes: dict[str, str] = {}  # concept_name -> node_id
        self._tech_nodes: dict[str, str] = {}  # tech_name -> node_id

    def build_from_guides(
        self,
        guides: list[dict[str, Any]],
    ) -> KnowledgeGraph:
        """
        Build knowledge graph from guide data.

        Args:
            guides: List of transformed guide dictionaries

        Returns:
            Complete knowledge graph
        """
        # Phase 1: Create document structure nodes
        for guide in guides:
            self._add_guide_structure(guide)

        # Phase 2: Extract and add concepts/technologies
        for guide in guides:
            self._extract_concepts(guide)

        # Phase 3: Create cross-reference edges
        self._create_cross_references(guides)

        # Phase 4: Create semantic relationships
        self._create_semantic_relationships()

        # Add metadata
        self._graph.metadata = {
            "total_nodes": len(self._graph.nodes),
            "total_edges": len(self._graph.edges),
            "node_types": self._count_node_types(),
            "edge_types": self._count_edge_types(),
        }

        return self._graph

    def _add_guide_structure(self, guide: dict[str, Any]) -> None:
        """Add guide and its sections as nodes."""
        guide_id = guide["metadata"]["id"]

        # Add guide node
        guide_node = GraphNode(
            id=guide_id,
            type=NodeType.GUIDE,
            label=guide["metadata"]["title"],
            properties={
                "category": guide["metadata"].get("category", ""),
                "difficulty": guide["metadata"].get("difficulty", ""),
                "word_count": guide["metadata"].get("word_count", 0),
                "tags": guide["metadata"].get("tags", []),
            },
        )
        self._graph.add_node(guide_node)

        # Add section nodes
        for section in guide.get("structure", {}).get("sections", []):
            section_id = f"{guide_id}:{section.get('id', '')}"

            section_node = GraphNode(
                id=section_id,
                type=NodeType.SECTION,
                label=section.get("heading", ""),
                properties={
                    "level": section.get("level", 1),
                    "content_preview": section.get("content", "")[:200],
                },
            )
            self._graph.add_node(section_node)

            # Add CONTAINS edge from guide to section
            self._graph.add_edge(GraphEdge(
                source=guide_id,
                target=section_id,
                type=EdgeType.CONTAINS,
            ))

        # Add code example nodes
        for i, code in enumerate(guide.get("content", {}).get("code_examples", [])):
            code_id = f"{guide_id}:code:{i}"

            code_node = GraphNode(
                id=code_id,
                type=NodeType.CODE_EXAMPLE,
                label=code.get("description", f"Code example {i+1}"),
                properties={
                    "language": code.get("language", ""),
                    "lines": code.get("line_count", 0),
                },
            )
            self._graph.add_node(code_node)

            self._graph.add_edge(GraphEdge(
                source=guide_id,
                target=code_id,
                type=EdgeType.HAS_EXAMPLE,
            ))

    def _extract_concepts(self, guide: dict[str, Any]) -> None:
        """Extract concepts and technologies from guide content."""
        guide_id = guide["metadata"]["id"]

        # Get all text content
        content_parts: list[str] = []
        for section in guide.get("structure", {}).get("sections", []):
            content_parts.append(section.get("content", ""))

        full_content = " ".join(content_parts)

        # Extract concepts
        for pattern in self.CONCEPT_PATTERNS:
            matches = re.findall(pattern, full_content, re.IGNORECASE)
            for match in matches:
                concept_name = match.lower().replace(".", " ").strip()
                self._add_concept_node(concept_name, guide_id)

        # Extract technologies
        for pattern in self.TECHNOLOGY_PATTERNS:
            matches = re.findall(pattern, full_content, re.IGNORECASE)
            for match in matches:
                tech_name = match.strip()
                self._add_technology_node(tech_name, guide_id)

    def _add_concept_node(self, concept_name: str, guide_id: str) -> None:
        """Add or link to a concept node."""
        # Normalize concept name
        concept_key = concept_name.lower().replace(" ", "_")

        if concept_key not in self._concept_nodes:
            # Create new concept node
            concept_id = f"concept:{concept_key}"
            concept_node = GraphNode(
                id=concept_id,
                type=NodeType.CONCEPT,
                label=concept_name.title(),
                properties={"mentions": 1},
            )
            self._graph.add_node(concept_node)
            self._concept_nodes[concept_key] = concept_id
        else:
            concept_id = self._concept_nodes[concept_key]
            # Update mention count
            node = self._graph.nodes[concept_id]
            node.properties["mentions"] = node.properties.get("mentions", 0) + 1

        # Add edge from guide to concept
        edge_exists = any(
            e.source == guide_id and e.target == concept_id
            for e in self._graph.edges
        )
        if not edge_exists:
            self._graph.add_edge(GraphEdge(
                source=guide_id,
                target=concept_id,
                type=EdgeType.REFERENCES,
            ))

    def _add_technology_node(self, tech_name: str, guide_id: str) -> None:
        """Add or link to a technology node."""
        tech_key = tech_name.lower()

        if tech_key not in self._tech_nodes:
            tech_id = f"tech:{tech_key}"
            tech_node = GraphNode(
                id=tech_id,
                type=NodeType.TECHNOLOGY,
                label=tech_name,
                properties={"mentions": 1},
            )
            self._graph.add_node(tech_node)
            self._tech_nodes[tech_key] = tech_id
        else:
            tech_id = self._tech_nodes[tech_key]
            node = self._graph.nodes[tech_id]
            node.properties["mentions"] = node.properties.get("mentions", 0) + 1

        # Add USES edge from guide to technology
        edge_exists = any(
            e.source == guide_id and e.target == tech_id
            for e in self._graph.edges
        )
        if not edge_exists:
            self._graph.add_edge(GraphEdge(
                source=guide_id,
                target=tech_id,
                type=EdgeType.USES,
            ))

    def _create_cross_references(self, guides: list[dict[str, Any]]) -> None:
        """Create edges for cross-references between guides."""
        # Build ID lookup
        guide_ids = {g["metadata"]["id"] for g in guides}

        for guide in guides:
            guide_id = guide["metadata"]["id"]
            internal_links = guide.get("content", {}).get("internal_links", [])

            for link in internal_links:
                target = link.get("target", "")

                # Extract guide ID from link
                target_id = self._resolve_link_target(target, guide_ids)

                if target_id and target_id != guide_id:
                    self._graph.add_edge(GraphEdge(
                        source=guide_id,
                        target=target_id,
                        type=EdgeType.REFERENCES,
                        properties={"anchor_text": link.get("text", "")},
                    ))

    def _resolve_link_target(
        self,
        target: str,
        valid_ids: set[str],
    ) -> str | None:
        """Resolve a link target to a guide ID."""
        # Remove .md extension and path
        target = target.replace(".md", "").split("/")[-1].split("#")[0]

        # Try exact match
        if target in valid_ids:
            return target

        # Try converting to slug
        slug = target.lower().replace(" ", "-")
        if slug in valid_ids:
            return slug

        # Try partial match
        for guide_id in valid_ids:
            if target.lower() in guide_id.lower():
                return guide_id

        return None

    def _create_semantic_relationships(self) -> None:
        """Create semantic relationships between concepts."""
        # Group concepts by their co-occurrence in guides
        concept_guides: dict[str, set[str]] = defaultdict(set)

        for edge in self._graph.edges:
            if edge.type == EdgeType.REFERENCES:
                node = self._graph.nodes.get(edge.target)
                if node and node.type == NodeType.CONCEPT:
                    concept_guides[edge.target].add(edge.source)

        # Create RELATED_TO edges for concepts that appear together
        concept_ids = list(concept_guides.keys())
        for i, c1 in enumerate(concept_ids):
            for c2 in concept_ids[i + 1:]:
                shared_guides = concept_guides[c1] & concept_guides[c2]
                if len(shared_guides) >= 2:  # At least 2 guides in common
                    weight = len(shared_guides) / max(
                        len(concept_guides[c1]),
                        len(concept_guides[c2]),
                    )
                    self._graph.add_edge(GraphEdge(
                        source=c1,
                        target=c2,
                        type=EdgeType.RELATED_TO,
                        weight=weight,
                        properties={"shared_guides": list(shared_guides)},
                    ))

    def _count_node_types(self) -> dict[str, int]:
        """Count nodes by type."""
        counts: dict[str, int] = defaultdict(int)
        for node in self._graph.nodes.values():
            counts[node.type.value] += 1
        return dict(counts)

    def _count_edge_types(self) -> dict[str, int]:
        """Count edges by type."""
        counts: dict[str, int] = defaultdict(int)
        for edge in self._graph.edges:
            counts[edge.type.value] += 1
        return dict(counts)


# =============================================================================
# Graph-based Retrieval
# =============================================================================


class GraphRetriever:
    """
    Graph-based retrieval for GraphRAG.

    Supports:
    - Multi-hop reasoning
    - Concept-based retrieval
    - Path-based context expansion
    """

    def __init__(self, graph: KnowledgeGraph) -> None:
        """Initialize with a knowledge graph."""
        self._graph = graph
        self._concept_index = self._build_concept_index()

    def _build_concept_index(self) -> dict[str, str]:
        """Build index mapping concept names to node IDs."""
        index: dict[str, str] = {}
        for node_id, node in self._graph.nodes.items():
            if node.type in (NodeType.CONCEPT, NodeType.TECHNOLOGY):
                # Index by label and variations
                label = node.label.lower()
                index[label] = node_id
                index[label.replace(" ", "_")] = node_id
                index[label.replace("-", "_")] = node_id
        return index

    def find_concepts(self, query: str) -> list[GraphNode]:
        """Find concepts mentioned in a query."""
        query_lower = query.lower()
        found: list[GraphNode] = []

        for term, node_id in self._concept_index.items():
            if term in query_lower:
                node = self._graph.nodes.get(node_id)
                if node and node not in found:
                    found.append(node)

        return found

    def expand_context(
        self,
        seed_nodes: list[str],
        max_hops: int = 2,
        max_nodes: int = 20,
    ) -> KnowledgeGraph:
        """
        Expand context from seed nodes using multi-hop traversal.

        Args:
            seed_nodes: Starting node IDs
            max_hops: Maximum traversal depth
            max_nodes: Maximum nodes to return

        Returns:
            Subgraph containing expanded context
        """
        visited: set[str] = set(seed_nodes)
        frontier = list(seed_nodes)

        for _ in range(max_hops):
            if len(visited) >= max_nodes:
                break

            new_frontier: list[str] = []
            for node_id in frontier:
                neighbors = self._graph.get_neighbors(node_id)
                for neighbor, edge in neighbors:
                    if neighbor.id not in visited:
                        visited.add(neighbor.id)
                        new_frontier.append(neighbor.id)

                        if len(visited) >= max_nodes:
                            break

                if len(visited) >= max_nodes:
                    break

            frontier = new_frontier

        return self._graph.subgraph(visited)

    def get_related_guides(
        self,
        guide_id: str,
        max_results: int = 5,
    ) -> list[tuple[str, float]]:
        """
        Get guides related to a given guide.

        Uses shared concepts and cross-references to find related guides.

        Args:
            guide_id: Source guide ID
            max_results: Maximum results to return

        Returns:
            List of (guide_id, relevance_score) tuples
        """
        if guide_id not in self._graph.nodes:
            return []

        # Get concepts and technologies used by this guide
        neighbors = self._graph.get_neighbors(
            guide_id,
            edge_types=[EdgeType.REFERENCES, EdgeType.USES],
            direction="outgoing",
        )

        related_concepts = {n.id for n, _ in neighbors}

        # Find other guides that share these concepts
        guide_scores: dict[str, float] = defaultdict(float)

        for concept_id in related_concepts:
            # Find guides that reference this concept
            concept_neighbors = self._graph.get_neighbors(
                concept_id,
                edge_types=[EdgeType.REFERENCES, EdgeType.USES],
                direction="incoming",
            )

            for neighbor, _ in concept_neighbors:
                if neighbor.type == NodeType.GUIDE and neighbor.id != guide_id:
                    guide_scores[neighbor.id] += 1.0

        # Normalize scores
        if related_concepts:
            max_score = len(related_concepts)
            guide_scores = {
                k: v / max_score
                for k, v in guide_scores.items()
            }

        # Sort and return top results
        sorted_guides = sorted(
            guide_scores.items(),
            key=lambda x: -x[1],
        )

        return sorted_guides[:max_results]

    def multi_hop_query(
        self,
        query: str,
        max_hops: int = 2,
    ) -> dict[str, Any]:
        """
        Perform multi-hop reasoning query.

        Args:
            query: User query
            max_hops: Maximum reasoning hops

        Returns:
            Dictionary with reasoning path and results
        """
        # Find initial concepts
        concepts = self.find_concepts(query)

        if not concepts:
            return {
                "query": query,
                "concepts_found": [],
                "paths": [],
                "related_guides": [],
            }

        # Get seed node IDs
        seed_ids = [c.id for c in concepts]

        # Expand context
        subgraph = self.expand_context(seed_ids, max_hops=max_hops)

        # Find guide nodes in subgraph
        guide_nodes = [
            n for n in subgraph.nodes.values()
            if n.type == NodeType.GUIDE
        ]

        # Build reasoning paths
        paths: list[dict[str, Any]] = []
        for guide in guide_nodes:
            for concept in concepts:
                graph_paths = self._graph.get_path(concept.id, guide.id, max_hops)
                if graph_paths:
                    for path in graph_paths[:2]:  # Limit paths per pair
                        paths.append({
                            "from": concept.label,
                            "to": guide.label,
                            "path": [
                                self._graph.nodes[nid].label
                                for nid in path
                                if nid in self._graph.nodes
                            ],
                        })

        return {
            "query": query,
            "concepts_found": [c.label for c in concepts],
            "paths": paths[:10],  # Limit total paths
            "related_guides": [
                {"id": g.id, "title": g.label}
                for g in guide_nodes
            ],
        }


# =============================================================================
# Persistence
# =============================================================================


def save_graph(graph: KnowledgeGraph, path: Path | str) -> None:
    """Save knowledge graph to JSON file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "nodes": {
            node_id: {
                "id": node.id,
                "type": node.type.value,
                "label": node.label,
                "properties": node.properties,
            }
            for node_id, node in graph.nodes.items()
        },
        "edges": [
            {
                "source": edge.source,
                "target": edge.target,
                "type": edge.type.value,
                "weight": edge.weight,
                "properties": edge.properties,
            }
            for edge in graph.edges
        ],
        "metadata": graph.metadata,
    }

    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def load_graph(path: Path | str) -> KnowledgeGraph:
    """Load knowledge graph from JSON file."""
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))

    graph = KnowledgeGraph()

    for node_data in data.get("nodes", {}).values():
        node = GraphNode(
            id=node_data["id"],
            type=NodeType(node_data["type"]),
            label=node_data["label"],
            properties=node_data.get("properties", {}),
        )
        graph.add_node(node)

    for edge_data in data.get("edges", []):
        edge = GraphEdge(
            source=edge_data["source"],
            target=edge_data["target"],
            type=EdgeType(edge_data["type"]),
            weight=edge_data.get("weight", 1.0),
            properties=edge_data.get("properties", {}),
        )
        graph.add_edge(edge)

    graph.metadata = data.get("metadata", {})

    return graph


# =============================================================================
# Factory Functions
# =============================================================================


def build_knowledge_graph(guides: list[dict[str, Any]]) -> KnowledgeGraph:
    """Build knowledge graph from guides."""
    builder = KnowledgeGraphBuilder()
    return builder.build_from_guides(guides)


def create_graph_retriever(graph: KnowledgeGraph) -> GraphRetriever:
    """Create a graph retriever from a knowledge graph."""
    return GraphRetriever(graph)
