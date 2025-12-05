"""
Embeddings and Vector Search System.

Provides embedding generation and vector similarity search
for semantic retrieval from the documentation knowledge base.

Supports:
- OpenAI text-embedding-3-small (cloud)
- Sentence Transformers all-MiniLM-L6-v2 (local)
- FAISS vector index for fast similarity search
"""

from __future__ import annotations

import json
import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import numpy as np
from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class EmbeddingResult(BaseModel):
    """Result of embedding a single text."""

    text: str
    embedding: list[float]
    token_count: int = 0
    model: str = ""


class VectorSearchResult(BaseModel):
    """A single vector search result."""

    id: str
    score: float
    content: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class VectorSearchResponse(BaseModel):
    """Complete vector search response."""

    query: str
    total_results: int
    results: list[VectorSearchResult] = Field(default_factory=list)
    took_ms: float = 0.0


# =============================================================================
# Embedding Providers
# =============================================================================


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the model name."""
        pass

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Return the embedding dimension."""
        pass

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        pass

    def embed_single(self, text: str) -> list[float]:
        """Embed a single text."""
        return self.embed([text])[0]


class OpenAIEmbeddings(EmbeddingProvider):
    """
    OpenAI embeddings using text-embedding-3-small.

    Requires OPENAI_API_KEY environment variable.
    """

    def __init__(
        self,
        model: str = "text-embedding-3-small",
        api_key: str | None = None,
    ) -> None:
        """
        Initialize OpenAI embeddings.

        Args:
            model: OpenAI embedding model name
            api_key: Optional API key (defaults to OPENAI_API_KEY env var)
        """
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError(
                "openai package required. Install with: pip install openai"
            )

        self._model = model
        self._client = OpenAI(api_key=api_key) if api_key else OpenAI()

        # Model dimensions
        self._dimensions = {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536,
        }

    @property
    def model_name(self) -> str:
        return self._model

    @property
    def dimension(self) -> int:
        return self._dimensions.get(self._model, 1536)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using OpenAI API."""
        if not texts:
            return []

        # OpenAI has a limit of ~8191 tokens per request
        # Process in batches of 100 texts
        batch_size = 100
        all_embeddings: list[list[float]] = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = self._client.embeddings.create(
                input=batch,
                model=self._model,
            )
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)

        return all_embeddings


class LocalEmbeddings(EmbeddingProvider):
    """
    Local embeddings using Sentence Transformers.

    Uses all-MiniLM-L6-v2 by default (384 dimensions, fast).
    """

    def __init__(
        self,
        model: str = "all-MiniLM-L6-v2",
        device: str | None = None,
    ) -> None:
        """
        Initialize local embeddings.

        Args:
            model: Sentence Transformer model name
            device: Device to use ('cpu', 'cuda', or None for auto)
        """
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError(
                "sentence-transformers package required. "
                "Install with: pip install sentence-transformers"
            )

        self._model_name = model
        self._model = SentenceTransformer(model, device=device)
        self._dimension = self._model.get_sentence_embedding_dimension()

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using local model."""
        if not texts:
            return []

        embeddings = self._model.encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=len(texts) > 10,
        )
        return embeddings.tolist()


class MockEmbeddings(EmbeddingProvider):
    """
    Mock embeddings for testing without external dependencies.

    Generates deterministic pseudo-random embeddings based on text hash.
    """

    def __init__(self, dimension: int = 384) -> None:
        """Initialize mock embeddings with specified dimension."""
        self._dimension = dimension

    @property
    def model_name(self) -> str:
        return "mock-embeddings"

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate deterministic mock embeddings."""
        embeddings = []
        for text in texts:
            # Create deterministic embedding from text hash
            hash_bytes = hashlib.sha256(text.encode()).digest()
            # Use hash to seed random state for reproducibility
            rng = np.random.default_rng(int.from_bytes(hash_bytes[:8], 'big'))
            embedding = rng.standard_normal(self._dimension)
            # Normalize to unit vector
            embedding = embedding / np.linalg.norm(embedding)
            embeddings.append(embedding.tolist())
        return embeddings


# =============================================================================
# Vector Index
# =============================================================================


class VectorIndex:
    """
    FAISS-based vector index for similarity search.

    Features:
    - Fast approximate nearest neighbor search
    - Save/load index to disk
    - Metadata storage for filtering
    """

    def __init__(
        self,
        dimension: int,
        index_type: Literal["flat", "ivf", "hnsw"] = "flat",
    ) -> None:
        """
        Initialize vector index.

        Args:
            dimension: Embedding dimension
            index_type: Index type (flat=exact, ivf/hnsw=approximate)
        """
        try:
            import faiss
        except ImportError:
            raise ImportError(
                "faiss-cpu package required. Install with: pip install faiss-cpu"
            )

        self._dimension = dimension
        self._index_type = index_type
        self._faiss = faiss

        # Create FAISS index
        if index_type == "flat":
            # Exact search using inner product (cosine similarity for normalized vectors)
            self._index = faiss.IndexFlatIP(dimension)
        elif index_type == "ivf":
            # IVF index for larger datasets
            quantizer = faiss.IndexFlatIP(dimension)
            self._index = faiss.IndexIVFFlat(quantizer, dimension, 100)
            self._index.nprobe = 10
        elif index_type == "hnsw":
            # HNSW index for very fast approximate search
            self._index = faiss.IndexHNSWFlat(dimension, 32)
        else:
            raise ValueError(f"Unknown index type: {index_type}")

        # Document storage
        self._documents: list[dict[str, Any]] = []
        self._id_to_idx: dict[str, int] = {}

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def size(self) -> int:
        return len(self._documents)

    def add(
        self,
        doc_id: str,
        embedding: list[float],
        content: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Add a document to the index.

        Args:
            doc_id: Unique document identifier
            embedding: Document embedding vector
            content: Document content
            metadata: Additional metadata
        """
        metadata = metadata or {}

        # Check if document already exists
        if doc_id in self._id_to_idx:
            # Update existing document
            idx = self._id_to_idx[doc_id]
            self._documents[idx] = {
                "id": doc_id,
                "content": content,
                "metadata": metadata,
            }
            # FAISS doesn't support in-place updates, so we'll rebuild on save
            return

        # Store document
        idx = len(self._documents)
        self._documents.append({
            "id": doc_id,
            "content": content,
            "metadata": metadata,
        })
        self._id_to_idx[doc_id] = idx

        # Add to FAISS index
        embedding_np = np.array([embedding], dtype=np.float32)
        # Normalize for cosine similarity
        self._faiss.normalize_L2(embedding_np)
        self._index.add(embedding_np)

    def add_batch(
        self,
        doc_ids: list[str],
        embeddings: list[list[float]],
        contents: list[str] | None = None,
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """
        Add multiple documents to the index.

        Args:
            doc_ids: Document identifiers
            embeddings: Embedding vectors
            contents: Document contents
            metadatas: Document metadata
        """
        contents = contents or [""] * len(doc_ids)
        metadatas = metadatas or [{}] * len(doc_ids)

        for doc_id, embedding, content, metadata in zip(
            doc_ids, embeddings, contents, metadatas
        ):
            self.add(doc_id, embedding, content, metadata)

    def search(
        self,
        query_embedding: list[float],
        k: int = 10,
        filter_fn: callable | None = None,
    ) -> list[VectorSearchResult]:
        """
        Search for similar documents.

        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            filter_fn: Optional filter function (doc_metadata -> bool)

        Returns:
            List of search results
        """
        if self.size == 0:
            return []

        # Normalize query
        query_np = np.array([query_embedding], dtype=np.float32)
        self._faiss.normalize_L2(query_np)

        # Search (get more results if filtering)
        search_k = k * 3 if filter_fn else k
        search_k = min(search_k, self.size)

        distances, indices = self._index.search(query_np, search_k)

        # Build results
        results: list[VectorSearchResult] = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx < 0:  # FAISS returns -1 for missing results
                continue

            doc = self._documents[idx]

            # Apply filter
            if filter_fn and not filter_fn(doc["metadata"]):
                continue

            results.append(VectorSearchResult(
                id=doc["id"],
                score=float(distance),  # Cosine similarity
                content=doc["content"],
                metadata=doc["metadata"],
            ))

            if len(results) >= k:
                break

        return results

    def save(self, path: str) -> None:
        """Save index to disk."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        # Save FAISS index
        self._faiss.write_index(self._index, str(path.with_suffix(".faiss")))

        # Save documents
        data = {
            "dimension": self._dimension,
            "index_type": self._index_type,
            "documents": self._documents,
            "id_to_idx": self._id_to_idx,
        }
        path.with_suffix(".json").write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8",
        )

    @classmethod
    def load(cls, path: str) -> "VectorIndex":
        """Load index from disk."""
        try:
            import faiss
        except ImportError:
            raise ImportError(
                "faiss-cpu package required. Install with: pip install faiss-cpu"
            )

        path = Path(path)

        # Load metadata
        data = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))

        # Create instance
        index = cls(data["dimension"], data["index_type"])
        index._documents = data["documents"]
        index._id_to_idx = data["id_to_idx"]

        # Load FAISS index
        index._index = faiss.read_index(str(path.with_suffix(".faiss")))

        return index


# =============================================================================
# Hybrid Search
# =============================================================================


class HybridSearcher:
    """
    Hybrid search combining BM25 keyword search with vector similarity.

    Uses reciprocal rank fusion (RRF) to combine results.
    """

    def __init__(
        self,
        vector_index: VectorIndex,
        bm25_index: Any,  # BM25Index from search.py
        embedding_provider: EmbeddingProvider,
        vector_weight: float = 0.5,
    ) -> None:
        """
        Initialize hybrid searcher.

        Args:
            vector_index: Vector index for semantic search
            bm25_index: BM25 index for keyword search
            embedding_provider: Provider for query embeddings
            vector_weight: Weight for vector results (0-1)
        """
        self._vector_index = vector_index
        self._bm25_index = bm25_index
        self._embedding_provider = embedding_provider
        self._vector_weight = vector_weight
        self._keyword_weight = 1.0 - vector_weight

    def search(
        self,
        query: str,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> VectorSearchResponse:
        """
        Perform hybrid search.

        Args:
            query: Search query
            k: Number of results
            filters: Optional filters

        Returns:
            Combined search results
        """
        import time
        start_time = time.time()

        # Get vector search results
        query_embedding = self._embedding_provider.embed_single(query)
        vector_results = self._vector_index.search(query_embedding, k * 2)

        # Get BM25 results
        bm25_response = self._bm25_index.search(query, filters=filters, limit=k * 2)

        # Combine using reciprocal rank fusion
        scores: dict[str, float] = {}
        contents: dict[str, str] = {}
        metadatas: dict[str, dict[str, Any]] = {}

        # Add vector scores
        for rank, result in enumerate(vector_results):
            rrf_score = self._vector_weight / (rank + 60)  # RRF constant = 60
            scores[result.id] = scores.get(result.id, 0) + rrf_score
            contents[result.id] = result.content
            metadatas[result.id] = result.metadata

        # Add BM25 scores
        for rank, result in enumerate(bm25_response.results):
            doc_id = result.id
            rrf_score = self._keyword_weight / (rank + 60)
            scores[doc_id] = scores.get(doc_id, 0) + rrf_score
            if doc_id not in contents:
                contents[doc_id] = result.content_preview
                metadatas[doc_id] = result.metadata

        # Sort by combined score
        sorted_ids = sorted(scores.keys(), key=lambda x: -scores[x])

        # Build results
        results: list[VectorSearchResult] = []
        for doc_id in sorted_ids[:k]:
            results.append(VectorSearchResult(
                id=doc_id,
                score=scores[doc_id],
                content=contents[doc_id],
                metadata=metadatas.get(doc_id, {}),
            ))

        took_ms = (time.time() - start_time) * 1000

        return VectorSearchResponse(
            query=query,
            total_results=len(results),
            results=results,
            took_ms=took_ms,
        )


# =============================================================================
# Embedding Index Builder
# =============================================================================


class EmbeddingIndexBuilder:
    """
    Builds vector index from chunks.

    Handles:
    - Embedding generation with progress
    - Caching of embeddings
    - Building FAISS index
    """

    def __init__(
        self,
        provider: EmbeddingProvider,
        cache_dir: Path | None = None,
    ) -> None:
        """
        Initialize builder.

        Args:
            provider: Embedding provider to use
            cache_dir: Optional directory for caching embeddings
        """
        self._provider = provider
        self._cache_dir = cache_dir
        self._embeddings_cache: dict[str, list[float]] = {}

        if cache_dir:
            cache_dir.mkdir(parents=True, exist_ok=True)
            self._load_cache()

    def _load_cache(self) -> None:
        """Load cached embeddings."""
        if not self._cache_dir:
            return

        cache_file = self._cache_dir / "embeddings_cache.json"
        if cache_file.exists():
            data = json.loads(cache_file.read_text(encoding="utf-8"))
            if data.get("model") == self._provider.model_name:
                self._embeddings_cache = data.get("embeddings", {})

    def _save_cache(self) -> None:
        """Save embeddings cache."""
        if not self._cache_dir:
            return

        cache_file = self._cache_dir / "embeddings_cache.json"
        data = {
            "model": self._provider.model_name,
            "embeddings": self._embeddings_cache,
        }
        cache_file.write_text(
            json.dumps(data, ensure_ascii=False),
            encoding="utf-8",
        )

    def _get_text_hash(self, text: str) -> str:
        """Get hash of text for caching."""
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    def build_from_chunks(
        self,
        chunks: list[dict[str, Any]],
        batch_size: int = 32,
        show_progress: bool = True,
    ) -> VectorIndex:
        """
        Build vector index from chunks.

        Args:
            chunks: List of chunk dictionaries
            batch_size: Batch size for embedding generation
            show_progress: Show progress bar

        Returns:
            Built vector index
        """
        # Create index
        index = VectorIndex(self._provider.dimension)

        # Collect texts to embed
        texts_to_embed: list[tuple[int, str, str]] = []  # (idx, hash, text)
        cached_embeddings: dict[int, list[float]] = {}

        for idx, chunk in enumerate(chunks):
            text = chunk.get("content", "")
            text_hash = self._get_text_hash(text)

            if text_hash in self._embeddings_cache:
                cached_embeddings[idx] = self._embeddings_cache[text_hash]
            else:
                texts_to_embed.append((idx, text_hash, text))

        # Generate embeddings for uncached texts
        if texts_to_embed and show_progress:
            print(f"  Generating {len(texts_to_embed)} embeddings...")

        new_embeddings: dict[int, list[float]] = {}
        for i in range(0, len(texts_to_embed), batch_size):
            batch = texts_to_embed[i:i + batch_size]
            texts = [t[2] for t in batch]

            embeddings = self._provider.embed(texts)

            for (idx, text_hash, _), embedding in zip(batch, embeddings):
                new_embeddings[idx] = embedding
                self._embeddings_cache[text_hash] = embedding

        # Save cache
        if texts_to_embed:
            self._save_cache()

        # Add all chunks to index
        for idx, chunk in enumerate(chunks):
            embedding = cached_embeddings.get(idx) or new_embeddings.get(idx)
            if embedding is None:
                continue

            index.add(
                doc_id=chunk.get("id", str(idx)),
                embedding=embedding,
                content=chunk.get("content", ""),
                metadata={
                    "guide_id": chunk.get("guide_id", ""),
                    "section_title": chunk.get("section_title", ""),
                    "chunk_type": chunk.get("chunk_type", ""),
                    "has_code": chunk.get("has_code", False),
                    "token_estimate": chunk.get("token_estimate", 0),
                },
            )

        return index


# =============================================================================
# Factory Functions
# =============================================================================


def get_embedding_provider(
    provider_type: Literal["openai", "local", "mock"] = "local",
    **kwargs: Any,
) -> EmbeddingProvider:
    """
    Get embedding provider by type.

    Args:
        provider_type: Provider type
        **kwargs: Provider-specific arguments

    Returns:
        Embedding provider instance
    """
    if provider_type == "openai":
        return OpenAIEmbeddings(**kwargs)
    elif provider_type == "local":
        return LocalEmbeddings(**kwargs)
    elif provider_type == "mock":
        return MockEmbeddings(**kwargs)
    else:
        raise ValueError(f"Unknown provider type: {provider_type}")


def build_vector_index(
    chunks: list[dict[str, Any]],
    provider_type: Literal["openai", "local", "mock"] = "local",
    cache_dir: Path | None = None,
    **kwargs: Any,
) -> VectorIndex:
    """
    Build vector index from chunks.

    Args:
        chunks: List of chunk dictionaries
        provider_type: Embedding provider type
        cache_dir: Optional cache directory
        **kwargs: Provider-specific arguments

    Returns:
        Built vector index
    """
    provider = get_embedding_provider(provider_type, **kwargs)
    builder = EmbeddingIndexBuilder(provider, cache_dir)
    return builder.build_from_chunks(chunks)
