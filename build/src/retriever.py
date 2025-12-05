"""
RAG Retrieval System.

Implements retrieval-augmented generation (RAG) pipeline
for the documentation knowledge base.

Features:
- Semantic retrieval using vector similarity
- Hybrid search (semantic + keyword)
- Context assembly with token budgeting
- Re-ranking for improved relevance
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from build.src.embeddings import (
    EmbeddingProvider,
    HybridSearcher,
    VectorIndex,
    VectorSearchResult,
    get_embedding_provider,
)
from build.src.search import BM25Index


# =============================================================================
# Data Models
# =============================================================================


class RetrievedContext(BaseModel):
    """A piece of retrieved context."""

    id: str
    content: str
    source: str = ""  # guide_id or filename
    section: str = ""
    relevance_score: float = 0.0
    token_count: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class RetrievalResult(BaseModel):
    """Complete retrieval result."""

    query: str
    contexts: list[RetrievedContext] = Field(default_factory=list)
    total_tokens: int = 0
    retrieval_method: str = ""
    took_ms: float = 0.0


class RAGPrompt(BaseModel):
    """Assembled RAG prompt with context."""

    system_prompt: str = ""
    context_block: str = ""
    user_query: str = ""
    total_tokens: int = 0
    sources: list[str] = Field(default_factory=list)


# =============================================================================
# Context Assembler
# =============================================================================


@dataclass
class ContextConfig:
    """Configuration for context assembly."""

    max_tokens: int = 4000
    max_contexts: int = 10
    include_metadata: bool = True
    dedup_threshold: float = 0.9
    format: Literal["markdown", "xml", "json"] = "markdown"


class ContextAssembler:
    """
    Assembles retrieved contexts into a coherent context block.

    Features:
    - Token budgeting
    - Deduplication
    - Multiple output formats
    - Source attribution
    """

    def __init__(self, config: ContextConfig | None = None) -> None:
        """Initialize context assembler."""
        self._config = config or ContextConfig()

        try:
            import tiktoken
            self._tokenizer = tiktoken.get_encoding("cl100k_base")
        except ImportError:
            self._tokenizer = None

    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        if self._tokenizer:
            return len(self._tokenizer.encode(text))
        # Fallback: estimate 4 characters per token
        return len(text) // 4

    def assemble(
        self,
        contexts: list[RetrievedContext],
        query: str = "",
    ) -> RAGPrompt:
        """
        Assemble contexts into a RAG prompt.

        Args:
            contexts: Retrieved contexts
            query: Original query

        Returns:
            Assembled RAG prompt
        """
        # Deduplicate contexts
        deduped = self._deduplicate(contexts)

        # Select contexts within token budget
        selected, total_tokens = self._select_within_budget(deduped)

        # Format context block
        context_block = self._format_contexts(selected)

        # Generate system prompt
        system_prompt = self._generate_system_prompt()

        # Collect sources
        sources = list({c.source for c in selected if c.source})

        return RAGPrompt(
            system_prompt=system_prompt,
            context_block=context_block,
            user_query=query,
            total_tokens=total_tokens + self.count_tokens(system_prompt),
            sources=sources,
        )

    def _deduplicate(
        self,
        contexts: list[RetrievedContext],
    ) -> list[RetrievedContext]:
        """Remove near-duplicate contexts."""
        if not contexts:
            return []

        result: list[RetrievedContext] = []
        seen_content: list[str] = []

        for ctx in contexts:
            # Check similarity with seen content
            is_duplicate = False
            for seen in seen_content:
                similarity = self._jaccard_similarity(ctx.content, seen)
                if similarity > self._config.dedup_threshold:
                    is_duplicate = True
                    break

            if not is_duplicate:
                result.append(ctx)
                seen_content.append(ctx.content)

        return result

    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """Compute Jaccard similarity between two texts."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = len(words1 & words2)
        union = len(words1 | words2)

        return intersection / union if union > 0 else 0.0

    def _select_within_budget(
        self,
        contexts: list[RetrievedContext],
    ) -> tuple[list[RetrievedContext], int]:
        """Select contexts within token budget."""
        selected: list[RetrievedContext] = []
        total_tokens = 0

        for ctx in contexts:
            if len(selected) >= self._config.max_contexts:
                break

            # Calculate tokens for this context
            ctx_tokens = ctx.token_count or self.count_tokens(ctx.content)

            # Check if we can fit this context
            if total_tokens + ctx_tokens > self._config.max_tokens:
                continue

            selected.append(ctx)
            total_tokens += ctx_tokens

        return selected, total_tokens

    def _format_contexts(
        self,
        contexts: list[RetrievedContext],
    ) -> str:
        """Format contexts into a context block."""
        if not contexts:
            return ""

        if self._config.format == "markdown":
            return self._format_markdown(contexts)
        elif self._config.format == "xml":
            return self._format_xml(contexts)
        elif self._config.format == "json":
            return self._format_json(contexts)
        else:
            return self._format_markdown(contexts)

    def _format_markdown(self, contexts: list[RetrievedContext]) -> str:
        """Format contexts as markdown."""
        parts: list[str] = []
        parts.append("# Relevant Documentation\n")

        for i, ctx in enumerate(contexts, 1):
            parts.append(f"## [{i}] {ctx.section or ctx.source}")
            if self._config.include_metadata and ctx.source:
                parts.append(f"*Source: {ctx.source}*\n")
            parts.append(ctx.content)
            parts.append("")  # Empty line between contexts

        return "\n".join(parts)

    def _format_xml(self, contexts: list[RetrievedContext]) -> str:
        """Format contexts as XML."""
        parts: list[str] = []
        parts.append("<documentation>")

        for i, ctx in enumerate(contexts, 1):
            parts.append(f'  <context id="{i}" source="{ctx.source}">')
            if ctx.section:
                parts.append(f"    <section>{ctx.section}</section>")
            parts.append(f"    <content>{ctx.content}</content>")
            parts.append("  </context>")

        parts.append("</documentation>")
        return "\n".join(parts)

    def _format_json(self, contexts: list[RetrievedContext]) -> str:
        """Format contexts as JSON."""
        data = {
            "documentation": [
                {
                    "id": i,
                    "source": ctx.source,
                    "section": ctx.section,
                    "content": ctx.content,
                }
                for i, ctx in enumerate(contexts, 1)
            ]
        }
        return json.dumps(data, indent=2, ensure_ascii=False)

    def _generate_system_prompt(self) -> str:
        """Generate system prompt for RAG."""
        return """You are a helpful AI assistant with access to documentation about AI agent development frameworks.

Use the provided documentation to answer questions accurately. When answering:
1. Base your response on the documentation provided
2. Cite specific sources when relevant
3. If the documentation doesn't contain relevant information, say so
4. Provide practical examples when applicable

Documentation is provided below in the context block."""


# =============================================================================
# RAG Retriever
# =============================================================================


@dataclass
class RetrieverConfig:
    """Configuration for RAG retriever."""

    # Search settings
    top_k: int = 10
    search_method: Literal["vector", "keyword", "hybrid"] = "hybrid"
    vector_weight: float = 0.6  # Weight for vector search in hybrid mode

    # Context settings
    context_config: ContextConfig = field(default_factory=ContextConfig)

    # Reranking
    rerank: bool = False
    rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class RAGRetriever:
    """
    RAG retrieval pipeline.

    Combines vector search, keyword search, and context assembly
    for retrieval-augmented generation.
    """

    def __init__(
        self,
        vector_index: VectorIndex | None = None,
        bm25_index: BM25Index | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        config: RetrieverConfig | None = None,
    ) -> None:
        """
        Initialize RAG retriever.

        Args:
            vector_index: Vector index for semantic search
            bm25_index: BM25 index for keyword search
            embedding_provider: Provider for query embeddings
            config: Retriever configuration
        """
        self._vector_index = vector_index
        self._bm25_index = bm25_index
        self._embedding_provider = embedding_provider
        self._config = config or RetrieverConfig()

        self._context_assembler = ContextAssembler(self._config.context_config)

        # Create hybrid searcher if both indexes available
        self._hybrid_searcher = None
        if vector_index and bm25_index and embedding_provider:
            self._hybrid_searcher = HybridSearcher(
                vector_index=vector_index,
                bm25_index=bm25_index,
                embedding_provider=embedding_provider,
                vector_weight=self._config.vector_weight,
            )

    def retrieve(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
    ) -> RetrievalResult:
        """
        Retrieve relevant contexts for a query.

        Args:
            query: User query
            filters: Optional filters

        Returns:
            Retrieval result with contexts
        """
        import time
        start_time = time.time()

        method = self._config.search_method

        # Perform search based on method
        if method == "hybrid" and self._hybrid_searcher:
            results = self._search_hybrid(query, filters)
            retrieval_method = "hybrid"
        elif method == "vector" and self._vector_index and self._embedding_provider:
            results = self._search_vector(query, filters)
            retrieval_method = "vector"
        elif self._bm25_index:
            results = self._search_keyword(query, filters)
            retrieval_method = "keyword"
        else:
            results = []
            retrieval_method = "none"

        # Rerank if enabled
        if self._config.rerank and results:
            results = self._rerank(query, results)

        # Convert to RetrievedContext objects
        contexts = [
            RetrievedContext(
                id=r.id,
                content=r.content,
                source=r.metadata.get("guide_id", ""),
                section=r.metadata.get("section_title", ""),
                relevance_score=r.score,
                token_count=r.metadata.get("token_estimate", 0),
                metadata=r.metadata,
            )
            for r in results
        ]

        took_ms = (time.time() - start_time) * 1000

        return RetrievalResult(
            query=query,
            contexts=contexts,
            total_tokens=sum(c.token_count for c in contexts),
            retrieval_method=retrieval_method,
            took_ms=took_ms,
        )

    def retrieve_and_assemble(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
    ) -> RAGPrompt:
        """
        Retrieve contexts and assemble into RAG prompt.

        Args:
            query: User query
            filters: Optional filters

        Returns:
            Assembled RAG prompt
        """
        result = self.retrieve(query, filters)
        return self._context_assembler.assemble(result.contexts, query)

    def _search_vector(
        self,
        query: str,
        filters: dict[str, Any] | None,
    ) -> list[VectorSearchResult]:
        """Perform vector search."""
        if not self._vector_index or not self._embedding_provider:
            return []

        query_embedding = self._embedding_provider.embed_single(query)

        # Create filter function if filters provided
        filter_fn = None
        if filters:
            def filter_fn(metadata: dict[str, Any]) -> bool:
                for key, value in filters.items():
                    if key in metadata and metadata[key] != value:
                        return False
                return True

        return self._vector_index.search(
            query_embedding,
            k=self._config.top_k,
            filter_fn=filter_fn,
        )

    def _search_keyword(
        self,
        query: str,
        filters: dict[str, Any] | None,
    ) -> list[VectorSearchResult]:
        """Perform keyword search."""
        if not self._bm25_index:
            return []

        response = self._bm25_index.search(
            query,
            filters=filters,
            limit=self._config.top_k,
        )

        return [
            VectorSearchResult(
                id=r.id,
                score=r.score,
                content=r.content_preview,
                metadata=r.metadata,
            )
            for r in response.results
        ]

    def _search_hybrid(
        self,
        query: str,
        filters: dict[str, Any] | None,
    ) -> list[VectorSearchResult]:
        """Perform hybrid search."""
        if not self._hybrid_searcher:
            return []

        response = self._hybrid_searcher.search(
            query,
            k=self._config.top_k,
            filters=filters,
        )

        return response.results

    def _rerank(
        self,
        query: str,
        results: list[VectorSearchResult],
    ) -> list[VectorSearchResult]:
        """Rerank results using cross-encoder."""
        try:
            from sentence_transformers import CrossEncoder
        except ImportError:
            # Reranking not available without sentence-transformers
            return results

        if not results:
            return results

        # Load cross-encoder model
        model = CrossEncoder(self._config.rerank_model)

        # Score each result
        pairs = [(query, r.content) for r in results]
        scores = model.predict(pairs)

        # Combine with original scores
        for result, score in zip(results, scores):
            result.score = float(score)

        # Sort by new scores
        results.sort(key=lambda r: -r.score)

        return results


# =============================================================================
# Factory Functions
# =============================================================================


def create_retriever(
    chunks_path: Path | str,
    vector_index_path: Path | str | None = None,
    bm25_index_path: Path | str | None = None,
    embedding_provider_type: Literal["openai", "local", "mock"] = "mock",
    config: RetrieverConfig | None = None,
    **provider_kwargs: Any,
) -> RAGRetriever:
    """
    Create a RAG retriever from saved indexes.

    Args:
        chunks_path: Path to chunks JSON file
        vector_index_path: Path to vector index (optional)
        bm25_index_path: Path to BM25 index (optional)
        embedding_provider_type: Embedding provider type
        config: Retriever configuration
        **provider_kwargs: Provider-specific arguments

    Returns:
        Configured RAG retriever
    """
    # Load vector index
    vector_index = None
    if vector_index_path and Path(vector_index_path).with_suffix(".json").exists():
        vector_index = VectorIndex.load(str(vector_index_path))

    # Load BM25 index
    bm25_index = None
    if bm25_index_path and Path(bm25_index_path).exists():
        bm25_index = BM25Index.load(str(bm25_index_path))

    # Get embedding provider
    embedding_provider = get_embedding_provider(
        embedding_provider_type,
        **provider_kwargs,
    )

    return RAGRetriever(
        vector_index=vector_index,
        bm25_index=bm25_index,
        embedding_provider=embedding_provider,
        config=config,
    )


def load_retriever_from_outputs(
    output_dir: Path | str,
    embedding_provider_type: Literal["openai", "local", "mock"] = "mock",
    config: RetrieverConfig | None = None,
) -> RAGRetriever:
    """
    Load retriever from standard ai-ready output directory.

    Args:
        output_dir: Path to ai-ready directory
        embedding_provider_type: Embedding provider type
        config: Retriever configuration

    Returns:
        Configured RAG retriever
    """
    output_dir = Path(output_dir)

    return create_retriever(
        chunks_path=output_dir / "embeddings" / "chunks.json",
        vector_index_path=output_dir / "embeddings" / "vector-index",
        bm25_index_path=output_dir / "search" / "bm25-index.json",
        embedding_provider_type=embedding_provider_type,
        config=config,
    )
