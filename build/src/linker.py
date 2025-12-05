"""
Cross-Reference and Link Resolution System.

Builds a comprehensive link graph between documents and resolves
all internal references for navigation and relationship mapping.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class LinkReference(BaseModel):
    """Represents a link reference between documents."""

    source_guide: str
    source_section: str = ""
    target_guide: str
    target_anchor: str = ""
    link_text: str = ""
    context: str = ""
    is_valid: bool = True
    error_message: str = ""


class CrossReference(BaseModel):
    """Bidirectional cross-reference between guides."""

    guide_a: str
    guide_b: str
    references_a_to_b: list[LinkReference] = Field(default_factory=list)
    references_b_to_a: list[LinkReference] = Field(default_factory=list)
    relationship_strength: float = 0.0  # Based on number of references


class GuideNode(BaseModel):
    """Node in the link graph representing a guide."""

    id: str
    title: str
    sections: list[str] = Field(default_factory=list)
    outgoing_links: list[str] = Field(default_factory=list)
    incoming_links: list[str] = Field(default_factory=list)
    link_count: int = 0


class LinkGraph(BaseModel):
    """Complete link graph for the documentation."""

    nodes: dict[str, GuideNode] = Field(default_factory=dict)
    edges: list[CrossReference] = Field(default_factory=list)
    broken_links: list[LinkReference] = Field(default_factory=list)
    statistics: dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# Link Resolver
# =============================================================================


class LinkResolver:
    """
    Resolves and validates internal links between documents.

    Builds a link graph showing how documents reference each other,
    identifies broken links, and computes relationship strengths.
    """

    def __init__(self) -> None:
        """Initialize link resolver."""
        self._guides: dict[str, dict[str, Any]] = {}
        self._sections: dict[str, set[str]] = {}  # guide_id -> set of section IDs
        self._filename_to_id: dict[str, str] = {}  # filename variants -> guide_id
        self._graph = LinkGraph()

    def add_guide(self, guide_data: dict[str, Any]) -> None:
        """
        Add a guide to the resolver.

        Args:
            guide_data: Transformed guide dictionary
        """
        guide_id = guide_data["metadata"]["id"]
        source_file = guide_data["metadata"].get("source_file", "")

        self._guides[guide_id] = guide_data

        # Also store by source filename (without extension) for link resolution
        if source_file:
            # Store mapping from filename to guide_id
            filename_key = source_file.replace(".md", "").replace("_", "-").lower()
            self._filename_to_id[filename_key] = guide_id
            # Also store with underscores preserved
            filename_key2 = source_file.replace(".md", "")
            self._filename_to_id[filename_key2] = guide_id
            self._filename_to_id[filename_key2.lower()] = guide_id

        # Extract section IDs
        sections = set()
        for section in guide_data.get("structure", {}).get("sections", []):
            if section.get("id"):
                sections.add(section["id"])
        self._sections[guide_id] = sections

        # Create node
        self._graph.nodes[guide_id] = GuideNode(
            id=guide_id,
            title=guide_data["metadata"]["title"],
            sections=list(sections),
        )

    def resolve_all(self) -> LinkGraph:
        """
        Resolve all links and build the complete link graph.

        Returns:
            LinkGraph with all nodes, edges, and broken links
        """
        # Process each guide's internal links
        for guide_id, guide_data in self._guides.items():
            self._process_guide_links(guide_id, guide_data)

        # Build cross-reference edges
        self._build_cross_references()

        # Compute statistics
        self._compute_statistics()

        return self._graph

    def _process_guide_links(
        self,
        source_guide: str,
        guide_data: dict[str, Any],
    ) -> None:
        """Process all internal links from a guide."""
        internal_links = guide_data.get("content", {}).get("internal_links", [])

        for link in internal_links:
            target_raw = link.get("target", "")
            anchor = link.get("anchor", "")
            text = link.get("text", "")
            context = link.get("context", "")

            if not target_raw:
                continue

            # Resolve target to guide_id
            # Try direct match first, then filename mapping
            target = target_raw
            if target not in self._guides:
                # Try filename mapping (with various transformations)
                resolved = self._filename_to_id.get(target)
                if not resolved:
                    resolved = self._filename_to_id.get(target.replace("_", "-").lower())
                if not resolved:
                    resolved = self._filename_to_id.get(target.lower())
                if resolved:
                    target = resolved

            # Validate the link
            ref = LinkReference(
                source_guide=source_guide,
                target_guide=target,
                target_anchor=anchor,
                link_text=text,
                context=context,
            )

            # Check if target guide exists
            if target not in self._guides:
                ref.is_valid = False
                ref.error_message = f"Target guide '{target_raw}' not found"
                self._graph.broken_links.append(ref)
            elif anchor and anchor not in self._sections.get(target, set()):
                ref.is_valid = False
                ref.error_message = f"Anchor '#{anchor}' not found in '{target}'"
                self._graph.broken_links.append(ref)
            else:
                # Valid link - update graph
                if source_guide in self._graph.nodes:
                    if target not in self._graph.nodes[source_guide].outgoing_links:
                        self._graph.nodes[source_guide].outgoing_links.append(target)
                        self._graph.nodes[source_guide].link_count += 1

                if target in self._graph.nodes:
                    if source_guide not in self._graph.nodes[target].incoming_links:
                        self._graph.nodes[target].incoming_links.append(source_guide)

    def _build_cross_references(self) -> None:
        """Build bidirectional cross-reference edges."""
        processed_pairs: set[tuple[str, str]] = set()

        for guide_id, node in self._graph.nodes.items():
            for target in node.outgoing_links:
                # Create canonical pair (alphabetically sorted)
                pair = tuple(sorted([guide_id, target]))
                if pair in processed_pairs:
                    continue
                processed_pairs.add(pair)

                # Count references in both directions
                a_to_b = self._count_references(pair[0], pair[1])
                b_to_a = self._count_references(pair[1], pair[0])

                if a_to_b > 0 or b_to_a > 0:
                    # Compute relationship strength (normalized)
                    total = a_to_b + b_to_a
                    max_possible = 10  # Normalize against reasonable max
                    strength = min(total / max_possible, 1.0)

                    cross_ref = CrossReference(
                        guide_a=pair[0],
                        guide_b=pair[1],
                        relationship_strength=strength,
                    )
                    self._graph.edges.append(cross_ref)

    def _count_references(self, source: str, target: str) -> int:
        """Count references from source to target."""
        if source not in self._guides:
            return 0

        count = 0
        internal_links = self._guides[source].get("content", {}).get("internal_links", [])
        for link in internal_links:
            if link.get("target") == target:
                count += 1
        return count

    def _compute_statistics(self) -> None:
        """Compute link graph statistics."""
        total_links = sum(node.link_count for node in self._graph.nodes.values())
        connected_guides = len([n for n in self._graph.nodes.values() if n.outgoing_links or n.incoming_links])

        # Find most connected guides
        by_outgoing = sorted(
            self._graph.nodes.values(),
            key=lambda n: len(n.outgoing_links),
            reverse=True,
        )
        by_incoming = sorted(
            self._graph.nodes.values(),
            key=lambda n: len(n.incoming_links),
            reverse=True,
        )

        self._graph.statistics = {
            "total_guides": len(self._graph.nodes),
            "total_links": total_links,
            "broken_links": len(self._graph.broken_links),
            "connected_guides": connected_guides,
            "cross_references": len(self._graph.edges),
            "most_referenced": [
                {"id": n.id, "incoming": len(n.incoming_links)}
                for n in by_incoming[:5]
            ],
            "most_referencing": [
                {"id": n.id, "outgoing": len(n.outgoing_links)}
                for n in by_outgoing[:5]
            ],
        }

    def get_related_guides(self, guide_id: str, max_results: int = 5) -> list[dict[str, Any]]:
        """
        Get guides most related to the given guide.

        Args:
            guide_id: Guide ID to find relations for
            max_results: Maximum number of results

        Returns:
            List of related guides with relationship info
        """
        if guide_id not in self._graph.nodes:
            return []

        related: dict[str, float] = {}

        # Add directly linked guides
        node = self._graph.nodes[guide_id]
        for target in node.outgoing_links:
            related[target] = related.get(target, 0) + 1.0
        for source in node.incoming_links:
            related[source] = related.get(source, 0) + 0.8  # Slightly lower weight for incoming

        # Sort by relationship strength
        sorted_related = sorted(related.items(), key=lambda x: -x[1])

        return [
            {
                "id": rid,
                "title": self._graph.nodes[rid].title if rid in self._graph.nodes else rid,
                "strength": strength,
            }
            for rid, strength in sorted_related[:max_results]
        ]


# =============================================================================
# Entity Extractor
# =============================================================================


class EntityExtractor:
    """
    Extracts named entities from documentation.

    Identifies:
    - Technologies and tools
    - Design patterns
    - Concepts and terms
    - Metrics and measurements
    """

    # Known technology patterns
    TECHNOLOGY_PATTERNS = {
        "frameworks": [
            "langchain", "llamaindex", "haystack", "semantic kernel",
            "autogen", "crewai", "langgraph", "dspy",
        ],
        "llm_providers": [
            "openai", "anthropic", "claude", "gpt-4", "gpt-5",
            "gemini", "mistral", "llama", "deepseek", "qwen",
        ],
        "databases": [
            "postgresql", "redis", "mongodb", "neo4j", "pinecone",
            "weaviate", "qdrant", "chroma", "milvus", "faiss",
        ],
        "tools": [
            "docker", "kubernetes", "terraform", "github actions",
            "temporal", "prefect", "airflow", "ray", "dask",
        ],
        "protocols": [
            "mcp", "openapi", "graphql", "grpc", "rest",
        ],
    }

    # Pattern keywords
    PATTERN_KEYWORDS = [
        "pattern", "architecture", "strategy", "approach",
        "technique", "method", "paradigm",
    ]

    # Concept indicators
    CONCEPT_INDICATORS = [
        "rag", "retrieval", "embedding", "vector", "semantic",
        "chunking", "reranking", "hallucination", "grounding",
        "context window", "token", "prompt engineering",
        "few-shot", "zero-shot", "chain of thought", "cot",
        "agent", "tool use", "function calling", "orchestration",
        "memory", "episodic", "semantic memory", "working memory",
    ]

    def __init__(self) -> None:
        """Initialize entity extractor."""
        self._entities: dict[str, dict[str, Any]] = {}

    def extract_from_guide(
        self,
        guide_data: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """
        Extract entities from a guide.

        Args:
            guide_data: Transformed guide dictionary

        Returns:
            List of extracted entities
        """
        guide_id = guide_data["metadata"]["id"]
        content = self._get_full_content(guide_data)
        content_lower = content.lower()

        entities: list[dict[str, Any]] = []

        # Extract technologies
        for category, techs in self.TECHNOLOGY_PATTERNS.items():
            for tech in techs:
                if tech in content_lower:
                    count = content_lower.count(tech)
                    entities.append({
                        "name": tech,
                        "type": "technology",
                        "category": category,
                        "mentions": count,
                        "source_guide": guide_id,
                    })

        # Extract concepts
        for concept in self.CONCEPT_INDICATORS:
            if concept in content_lower:
                count = content_lower.count(concept)
                if count >= 2:  # Only include if mentioned multiple times
                    entities.append({
                        "name": concept,
                        "type": "concept",
                        "mentions": count,
                        "source_guide": guide_id,
                    })

        # Extract patterns from headers
        for section in guide_data.get("structure", {}).get("sections", []):
            heading = section.get("heading", "").lower()
            if any(kw in heading for kw in self.PATTERN_KEYWORDS):
                entities.append({
                    "name": section.get("heading", ""),
                    "type": "pattern",
                    "section_id": section.get("id"),
                    "source_guide": guide_id,
                })

        return entities

    def _get_full_content(self, guide_data: dict[str, Any]) -> str:
        """Get full text content from guide."""
        parts = []

        # Add title
        parts.append(guide_data.get("metadata", {}).get("title", ""))

        # Add section content
        for section in guide_data.get("structure", {}).get("sections", []):
            parts.append(section.get("heading", ""))
            parts.append(section.get("content", ""))

        return " ".join(parts)

    def build_entity_index(
        self,
        guides: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Build a complete entity index across all guides.

        Args:
            guides: List of transformed guide dictionaries

        Returns:
            Entity index with aggregated information
        """
        all_entities: dict[str, dict[str, Any]] = {}

        for guide in guides:
            entities = self.extract_from_guide(guide)
            for entity in entities:
                name = entity["name"]
                if name not in all_entities:
                    all_entities[name] = {
                        "name": name,
                        "type": entity["type"],
                        "category": entity.get("category", ""),
                        "total_mentions": 0,
                        "guides": [],
                    }

                all_entities[name]["total_mentions"] += entity.get("mentions", 1)
                if entity["source_guide"] not in all_entities[name]["guides"]:
                    all_entities[name]["guides"].append(entity["source_guide"])

        # Sort by total mentions
        sorted_entities = sorted(
            all_entities.values(),
            key=lambda e: e["total_mentions"],
            reverse=True,
        )

        # Build index
        return {
            "entities": sorted_entities,
            "by_type": self._group_by_type(sorted_entities),
            "statistics": {
                "total_entities": len(sorted_entities),
                "technologies": len([e for e in sorted_entities if e["type"] == "technology"]),
                "concepts": len([e for e in sorted_entities if e["type"] == "concept"]),
                "patterns": len([e for e in sorted_entities if e["type"] == "pattern"]),
            },
        }

    def _group_by_type(
        self,
        entities: list[dict[str, Any]],
    ) -> dict[str, list[dict[str, Any]]]:
        """Group entities by type."""
        grouped: dict[str, list[dict[str, Any]]] = {}
        for entity in entities:
            entity_type = entity["type"]
            if entity_type not in grouped:
                grouped[entity_type] = []
            grouped[entity_type].append(entity)
        return grouped


# =============================================================================
# Topic Clusterer
# =============================================================================


class TopicClusterer:
    """
    Clusters guides by topic similarity.

    Uses tag overlap and entity co-occurrence to identify
    topic clusters in the documentation.
    """

    def __init__(self) -> None:
        """Initialize topic clusterer."""
        pass

    def cluster_guides(
        self,
        guides: list[dict[str, Any]],
        min_similarity: float = 0.3,
    ) -> list[dict[str, Any]]:
        """
        Cluster guides by topic similarity.

        Args:
            guides: List of transformed guide dictionaries
            min_similarity: Minimum similarity threshold for clustering

        Returns:
            List of topic clusters
        """
        # Build tag vectors
        guide_tags: dict[str, set[str]] = {}
        for guide in guides:
            guide_id = guide["metadata"]["id"]
            tags = set(guide["metadata"].get("tags", []))
            # Add category as a tag
            tags.add(guide["metadata"].get("category", ""))
            guide_tags[guide_id] = tags

        # Compute pairwise similarities
        similarities: list[tuple[str, str, float]] = []
        guide_ids = list(guide_tags.keys())

        for i, id_a in enumerate(guide_ids):
            for id_b in guide_ids[i + 1:]:
                sim = self._jaccard_similarity(guide_tags[id_a], guide_tags[id_b])
                if sim >= min_similarity:
                    similarities.append((id_a, id_b, sim))

        # Simple clustering: group highly similar guides
        clusters: list[dict[str, Any]] = []
        clustered: set[str] = set()

        # Sort by similarity (highest first)
        similarities.sort(key=lambda x: -x[2])

        for id_a, id_b, sim in similarities:
            if id_a in clustered and id_b in clustered:
                continue

            # Find or create cluster
            cluster_found = False
            for cluster in clusters:
                if id_a in cluster["guides"] or id_b in cluster["guides"]:
                    if id_a not in cluster["guides"]:
                        cluster["guides"].append(id_a)
                        clustered.add(id_a)
                    if id_b not in cluster["guides"]:
                        cluster["guides"].append(id_b)
                        clustered.add(id_b)
                    cluster_found = True
                    break

            if not cluster_found:
                # Create new cluster
                common_tags = guide_tags[id_a] & guide_tags[id_b]
                cluster_name = self._generate_cluster_name(common_tags)
                clusters.append({
                    "name": cluster_name,
                    "guides": [id_a, id_b],
                    "common_tags": list(common_tags),
                })
                clustered.add(id_a)
                clustered.add(id_b)

        # Add unclustered guides as individual clusters
        for guide_id in guide_ids:
            if guide_id not in clustered:
                tags = guide_tags[guide_id]
                clusters.append({
                    "name": self._generate_cluster_name(tags),
                    "guides": [guide_id],
                    "common_tags": list(tags),
                })

        return clusters

    def _jaccard_similarity(self, set_a: set[str], set_b: set[str]) -> float:
        """Compute Jaccard similarity between two sets."""
        if not set_a or not set_b:
            return 0.0
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        return intersection / union if union > 0 else 0.0

    def _generate_cluster_name(self, tags: set[str]) -> str:
        """Generate a cluster name from common tags."""
        # Priority order for naming
        priority_tags = ["rag", "agent", "memory", "orchestration", "production", "evaluation"]

        for tag in priority_tags:
            if tag in tags:
                return tag.replace("-", " ").title()

        # Use first non-empty tag
        for tag in sorted(tags):
            if tag and tag != "implementation":
                return tag.replace("-", " ").title()

        return "General"


# =============================================================================
# Main Functions
# =============================================================================


def build_link_graph(guides: list[dict[str, Any]]) -> LinkGraph:
    """
    Build complete link graph from guides.

    Args:
        guides: List of transformed guide dictionaries

    Returns:
        Complete LinkGraph
    """
    resolver = LinkResolver()
    for guide in guides:
        resolver.add_guide(guide)
    return resolver.resolve_all()


def extract_all_entities(guides: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Extract all entities from guides.

    Args:
        guides: List of transformed guide dictionaries

    Returns:
        Entity index
    """
    extractor = EntityExtractor()
    return extractor.build_entity_index(guides)


def cluster_by_topic(guides: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Cluster guides by topic.

    Args:
        guides: List of transformed guide dictionaries

    Returns:
        List of topic clusters
    """
    clusterer = TopicClusterer()
    return clusterer.cluster_guides(guides)
