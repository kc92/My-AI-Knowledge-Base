"""Build system source modules."""

from build.src.parser import MarkdownParser
from build.src.transformer import JSONTransformer, YAMLTransformer, JSONLDTransformer
from build.src.validator import SchemaValidator
from build.src.linker import LinkResolver, EntityExtractor, TopicClusterer
from build.src.chunker import SemanticChunker, ChunkingConfig
from build.src.search import BM25Index, SearchIndexBuilder

# Optional RAG components (require embeddings dependencies)
try:
    from build.src.embeddings import (
        EmbeddingProvider,
        OpenAIEmbeddings,
        LocalEmbeddings,
        MockEmbeddings,
        VectorIndex,
        HybridSearcher,
        EmbeddingIndexBuilder,
        get_embedding_provider,
        build_vector_index,
    )
    from build.src.retriever import (
        RAGRetriever,
        ContextAssembler,
        RetrievedContext,
        RetrievalResult,
        RAGPrompt,
        RetrieverConfig,
        ContextConfig,
        create_retriever,
        load_retriever_from_outputs,
    )
    _HAS_EMBEDDINGS = True
except ImportError:
    _HAS_EMBEDDINGS = False

__all__ = [
    "MarkdownParser",
    "JSONTransformer",
    "YAMLTransformer",
    "JSONLDTransformer",
    "SchemaValidator",
    "LinkResolver",
    "EntityExtractor",
    "TopicClusterer",
    "SemanticChunker",
    "ChunkingConfig",
    "BM25Index",
    "SearchIndexBuilder",
]

# Add RAG exports if available
if _HAS_EMBEDDINGS:
    __all__.extend([
        "EmbeddingProvider",
        "OpenAIEmbeddings",
        "LocalEmbeddings",
        "MockEmbeddings",
        "VectorIndex",
        "HybridSearcher",
        "EmbeddingIndexBuilder",
        "get_embedding_provider",
        "build_vector_index",
        "RAGRetriever",
        "ContextAssembler",
        "RetrievedContext",
        "RetrievalResult",
        "RAGPrompt",
        "RetrieverConfig",
        "ContextConfig",
        "create_retriever",
        "load_retriever_from_outputs",
    ])

# Graph components (always available)
from build.src.graph import (
    KnowledgeGraph,
    KnowledgeGraphBuilder,
    GraphRetriever,
    GraphNode,
    GraphEdge,
    NodeType,
    EdgeType,
    build_knowledge_graph,
    create_graph_retriever,
    save_graph,
    load_graph,
)

__all__.extend([
    "KnowledgeGraph",
    "KnowledgeGraphBuilder",
    "GraphRetriever",
    "GraphNode",
    "GraphEdge",
    "NodeType",
    "EdgeType",
    "build_knowledge_graph",
    "create_graph_retriever",
    "save_graph",
    "load_graph",
])
