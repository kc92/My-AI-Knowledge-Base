"""
Search Index and Retrieval System.

Implements BM25 full-text search with faceted filtering
for the documentation knowledge base.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class SearchResult(BaseModel):
    """A single search result."""

    id: str
    guide_id: str
    title: str
    section: str = ""
    content_preview: str = ""
    score: float = 0.0
    highlights: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SearchResponse(BaseModel):
    """Complete search response."""

    query: str
    total_results: int
    results: list[SearchResult] = Field(default_factory=list)
    facets: dict[str, dict[str, int]] = Field(default_factory=dict)
    took_ms: float = 0.0


# =============================================================================
# BM25 Implementation
# =============================================================================


class BM25Index:
    """
    BM25 (Best Matching 25) search index implementation.

    Features:
    - Full-text search with relevance ranking
    - Faceted filtering (category, tags, difficulty)
    - Phrase search support
    - Field boosting
    """

    # BM25 parameters
    K1 = 1.2  # Term frequency saturation
    B = 0.75  # Length normalization

    def __init__(self) -> None:
        """Initialize BM25 index."""
        # Document storage
        self._documents: dict[str, dict[str, Any]] = {}

        # Inverted index: term -> {doc_id -> term_frequency}
        self._inverted_index: dict[str, dict[str, int]] = {}

        # Document lengths
        self._doc_lengths: dict[str, int] = {}

        # Average document length
        self._avg_doc_length: float = 0.0

        # Document frequency: term -> number of docs containing term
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

    def add_document(
        self,
        doc_id: str,
        content: str,
        title: str = "",
        guide_id: str = "",
        section: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Add a document to the index.

        Args:
            doc_id: Unique document identifier
            content: Document content to index
            title: Document title (boosted in search)
            guide_id: Parent guide ID
            section: Section name
            metadata: Additional metadata for filtering
        """
        metadata = metadata or {}

        # Store document
        self._documents[doc_id] = {
            "content": content,
            "title": title,
            "guide_id": guide_id,
            "section": section,
            "metadata": metadata,
        }

        # Tokenize content (title gets more weight)
        tokens = self._tokenize(f"{title} {title} {title} {content}")

        # Update document length
        self._doc_lengths[doc_id] = len(tokens)

        # Update inverted index
        term_counts = Counter(tokens)
        for term, count in term_counts.items():
            if term not in self._inverted_index:
                self._inverted_index[term] = {}
            self._inverted_index[term][doc_id] = count

            # Update document frequency
            if term not in self._doc_frequency:
                self._doc_frequency[term] = 0
            self._doc_frequency[term] += 1

        # Update facets
        self._update_facets(doc_id, metadata)

        self._total_docs += 1

    def build(self) -> None:
        """Finalize index building and compute statistics."""
        if self._total_docs > 0:
            self._avg_doc_length = sum(self._doc_lengths.values()) / self._total_docs

    def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 10,
        offset: int = 0,
    ) -> SearchResponse:
        """
        Search the index.

        Args:
            query: Search query
            filters: Optional filters (category, tags, etc.)
            limit: Maximum results to return
            offset: Results offset for pagination

        Returns:
            SearchResponse with results and facets
        """
        import time
        start_time = time.time()

        filters = filters or {}

        # Tokenize query
        query_tokens = self._tokenize(query)

        if not query_tokens:
            return SearchResponse(query=query, total_results=0)

        # Get candidate documents (those containing at least one query term)
        candidates = self._get_candidates(query_tokens, filters)

        # Score documents
        scored_docs: list[tuple[str, float]] = []
        for doc_id in candidates:
            score = self._compute_bm25_score(doc_id, query_tokens)
            if score > 0:
                scored_docs.append((doc_id, score))

        # Sort by score
        scored_docs.sort(key=lambda x: -x[1])

        # Apply pagination
        total_results = len(scored_docs)
        paginated = scored_docs[offset:offset + limit]

        # Build results
        results: list[SearchResult] = []
        for doc_id, score in paginated:
            doc = self._documents[doc_id]
            result = SearchResult(
                id=doc_id,
                guide_id=doc["guide_id"],
                title=doc["title"],
                section=doc["section"],
                content_preview=self._get_preview(doc["content"], query_tokens),
                score=score,
                highlights=self._get_highlights(doc["content"], query_tokens),
                metadata=doc["metadata"],
            )
            results.append(result)

        # Compute facets for filtered results
        facets = self._compute_facets(candidates)

        took_ms = (time.time() - start_time) * 1000

        return SearchResponse(
            query=query,
            total_results=total_results,
            results=results,
            facets=facets,
            took_ms=took_ms,
        )

    def _tokenize(self, text: str) -> list[str]:
        """Tokenize text into searchable terms."""
        # Convert to lowercase
        text = text.lower()

        # Remove code blocks (don't index code content for text search)
        text = re.sub(r"```[\s\S]*?```", " ", text)

        # Remove URLs
        text = re.sub(r"https?://\S+", " ", text)

        # Extract words
        tokens = re.findall(r"\b[a-z][a-z0-9]*\b", text)

        # Filter very short tokens
        tokens = [t for t in tokens if len(t) > 1]

        return tokens

    def _update_facets(self, doc_id: str, metadata: dict[str, Any]) -> None:
        """Update facet indexes."""
        for facet_name in ["category", "difficulty"]:
            value = metadata.get(facet_name, "")
            if value:
                if value not in self._facets[facet_name]:
                    self._facets[facet_name][value] = set()
                self._facets[facet_name][value].add(doc_id)

        # Tags facet
        tags = metadata.get("tags", [])
        for tag in tags:
            if tag not in self._facets["tags"]:
                self._facets["tags"][tag] = set()
            self._facets["tags"][tag].add(doc_id)

        # Has code facet
        has_code = "yes" if metadata.get("has_code", False) else "no"
        if has_code not in self._facets["has_code"]:
            self._facets["has_code"][has_code] = set()
        self._facets["has_code"][has_code].add(doc_id)

    def _get_candidates(
        self,
        query_tokens: list[str],
        filters: dict[str, Any],
    ) -> set[str]:
        """Get candidate document IDs matching query and filters."""
        # Start with all documents containing any query term
        candidates: set[str] = set()
        for token in query_tokens:
            if token in self._inverted_index:
                candidates.update(self._inverted_index[token].keys())

        # Apply filters
        for facet_name, facet_value in filters.items():
            if facet_name in self._facets and facet_value:
                if isinstance(facet_value, list):
                    # OR filter for multiple values
                    matching = set()
                    for val in facet_value:
                        if val in self._facets[facet_name]:
                            matching.update(self._facets[facet_name][val])
                    candidates &= matching
                else:
                    if facet_value in self._facets[facet_name]:
                        candidates &= self._facets[facet_name][facet_value]
                    else:
                        candidates = set()

        return candidates

    def _compute_bm25_score(
        self,
        doc_id: str,
        query_tokens: list[str],
    ) -> float:
        """Compute BM25 score for a document."""
        if self._total_docs == 0 or self._avg_doc_length == 0:
            return 0.0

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
            idf = math.log(
                (self._total_docs - df + 0.5) / (df + 0.5) + 1
            )

            # TF component with length normalization
            tf_component = (tf * (self.K1 + 1)) / (
                tf + self.K1 * (1 - self.B + self.B * doc_length / self._avg_doc_length)
            )

            score += idf * tf_component

        return score

    def _get_preview(
        self,
        content: str,
        query_tokens: list[str],
        max_length: int = 200,
    ) -> str:
        """Get a preview snippet containing query terms."""
        # Find the first occurrence of any query term
        content_lower = content.lower()
        best_pos = len(content)

        for token in query_tokens:
            pos = content_lower.find(token)
            if pos != -1 and pos < best_pos:
                best_pos = pos

        # Extract snippet around the match
        start = max(0, best_pos - 50)
        end = min(len(content), start + max_length)

        snippet = content[start:end]

        # Clean up snippet
        if start > 0:
            snippet = "..." + snippet
        if end < len(content):
            snippet = snippet + "..."

        return snippet.strip()

    def _get_highlights(
        self,
        content: str,
        query_tokens: list[str],
        max_highlights: int = 3,
    ) -> list[str]:
        """Get highlighted snippets containing query terms."""
        highlights: list[str] = []
        content_lower = content.lower()

        for token in query_tokens:
            if len(highlights) >= max_highlights:
                break

            pos = content_lower.find(token)
            while pos != -1 and len(highlights) < max_highlights:
                # Extract context around match
                start = max(0, pos - 30)
                end = min(len(content), pos + len(token) + 30)

                snippet = content[start:end]
                if start > 0:
                    snippet = "..." + snippet
                if end < len(content):
                    snippet = snippet + "..."

                highlights.append(snippet)

                # Find next occurrence
                pos = content_lower.find(token, pos + 1)

        return highlights

    def _compute_facets(self, doc_ids: set[str]) -> dict[str, dict[str, int]]:
        """Compute facet counts for document set."""
        facets: dict[str, dict[str, int]] = {}

        for facet_name, facet_values in self._facets.items():
            facets[facet_name] = {}
            for value, value_docs in facet_values.items():
                count = len(doc_ids & value_docs)
                if count > 0:
                    facets[facet_name][value] = count

        return facets

    def save(self, path: str) -> None:
        """Save index to file."""
        data = {
            "documents": self._documents,
            "inverted_index": {
                term: dict(docs)
                for term, docs in self._inverted_index.items()
            },
            "doc_lengths": self._doc_lengths,
            "doc_frequency": self._doc_frequency,
            "total_docs": self._total_docs,
            "avg_doc_length": self._avg_doc_length,
            "facets": {
                name: {val: list(docs) for val, docs in values.items()}
                for name, values in self._facets.items()
            },
        }

        Path(path).write_text(json.dumps(data), encoding="utf-8")

    @classmethod
    def load(cls, path: str) -> "BM25Index":
        """Load index from file."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))

        index = cls()
        index._documents = data["documents"]
        index._inverted_index = {
            term: dict(docs)
            for term, docs in data["inverted_index"].items()
        }
        index._doc_lengths = data["doc_lengths"]
        index._doc_frequency = data["doc_frequency"]
        index._total_docs = data["total_docs"]
        index._avg_doc_length = data["avg_doc_length"]
        index._facets = {
            name: {val: set(docs) for val, docs in values.items()}
            for name, values in data["facets"].items()
        }

        return index


# =============================================================================
# Search Index Builder
# =============================================================================


class SearchIndexBuilder:
    """
    Builds search index from guides and chunks.

    Supports indexing:
    - Full guides
    - Individual sections
    - Semantic chunks
    """

    def __init__(self) -> None:
        """Initialize builder."""
        self._index = BM25Index()

    def add_guide(self, guide_data: dict[str, Any]) -> None:
        """Add a guide to the index."""
        guide_id = guide_data["metadata"]["id"]
        title = guide_data["metadata"]["title"]
        metadata = {
            "category": guide_data["metadata"].get("category", ""),
            "difficulty": guide_data["metadata"].get("difficulty", ""),
            "tags": guide_data["metadata"].get("tags", []),
        }

        # Index each section
        for section in guide_data.get("structure", {}).get("sections", []):
            section_id = section.get("id", "")
            section_title = section.get("heading", "")
            content = section.get("content", "")

            if not content:
                continue

            doc_id = f"{guide_id}:{section_id}"

            self._index.add_document(
                doc_id=doc_id,
                content=content,
                title=f"{title} - {section_title}",
                guide_id=guide_id,
                section=section_title,
                metadata=metadata,
            )

    def add_chunk(self, chunk: dict[str, Any]) -> None:
        """Add a chunk to the index."""
        self._index.add_document(
            doc_id=chunk["id"],
            content=chunk["content"],
            title=chunk.get("section_title", ""),
            guide_id=chunk["guide_id"],
            section=chunk.get("section_title", ""),
            metadata={
                "has_code": chunk.get("has_code", False),
                "has_table": chunk.get("has_table", False),
                "code_languages": chunk.get("code_languages", []),
            },
        )

    def build(self) -> BM25Index:
        """Finalize and return the index."""
        self._index.build()
        return self._index


# =============================================================================
# Main Functions
# =============================================================================


def build_search_index(guides: list[dict[str, Any]]) -> BM25Index:
    """
    Build search index from guides.

    Args:
        guides: List of transformed guide dictionaries

    Returns:
        BM25Index ready for search
    """
    builder = SearchIndexBuilder()
    for guide in guides:
        builder.add_guide(guide)
    return builder.build()


def build_chunk_search_index(chunks: list[dict[str, Any]]) -> BM25Index:
    """
    Build search index from chunks.

    Args:
        chunks: List of chunk dictionaries

    Returns:
        BM25Index ready for search
    """
    builder = SearchIndexBuilder()
    for chunk in chunks:
        builder.add_chunk(chunk)
    return builder.build()
