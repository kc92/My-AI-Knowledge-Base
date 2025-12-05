"""
Complete Build Script - Runs Phase 1, 2, and optionally Phase 3.

Generates all AI-readable outputs:
- JSON, YAML, JSON-LD formats (Phase 1)
- Link graph, entities, clusters, chunks, search index (Phase 2)
- Vector embeddings index (Phase 3 - optional)
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from build.src.parser import MarkdownParser
from build.src.transformer import (
    JSONTransformer, YAMLTransformer, JSONLDTransformer,
    generate_index, generate_code_collection
)
from build.src.linker import LinkResolver, EntityExtractor, TopicClusterer
from build.src.chunker import SemanticChunker, ChunkingConfig
from build.src.search import SearchIndexBuilder


def build_embeddings(
    chunks_data: dict,
    output_dir: Path,
    provider: str = "mock",
) -> None:
    """Build vector embeddings index (Phase 3)."""
    try:
        from build.src.embeddings import EmbeddingIndexBuilder, get_embedding_provider
    except ImportError:
        print("  [SKIP] Embedding dependencies not installed")
        print("         Install with: pip install numpy faiss-cpu")
        return

    print("Building vector embeddings...")
    chunks = chunks_data.get("chunks", [])

    try:
        embedding_provider = get_embedding_provider(provider)
        print(f"  Provider: {embedding_provider.model_name}")
        print(f"  Dimension: {embedding_provider.dimension}")

        cache_dir = output_dir / "embeddings" / "cache"
        builder = EmbeddingIndexBuilder(embedding_provider, cache_dir)
        vector_index = builder.build_from_chunks(chunks)

        index_path = output_dir / "embeddings" / "vector-index"
        vector_index.save(str(index_path))
        print(f"  Indexed: {vector_index.size} documents")
    except Exception as e:
        print(f"  [ERROR] Failed to build embeddings: {e}")


def build_knowledge_graph_phase(guides: list, output_dir: Path) -> None:
    """Build knowledge graph (Phase 4)."""
    from build.src.graph import KnowledgeGraphBuilder, save_graph

    print("Building knowledge graph...")
    builder = KnowledgeGraphBuilder()
    graph = builder.build_from_guides(guides)

    graph_path = output_dir / "graph" / "knowledge-graph.json"
    save_graph(graph, graph_path)

    print(f"  Nodes: {len(graph.nodes)}")
    print(f"  Edges: {len(graph.edges)}")

    node_types = graph.metadata.get("node_types", {})
    for ntype, count in sorted(node_types.items(), key=lambda x: -x[1])[:5]:
        print(f"    {ntype}: {count}")


def main():
    """Run complete build."""
    # Parse arguments
    arg_parser = argparse.ArgumentParser(description="Build AI-readable documentation")
    arg_parser.add_argument("--embeddings", action="store_true", help="Build vector embeddings (Phase 3)")
    arg_parser.add_argument("--graph", action="store_true", help="Build knowledge graph (Phase 4)")
    arg_parser.add_argument("--all", action="store_true", help="Build all optional phases")
    arg_parser.add_argument("--provider", default="mock", choices=["openai", "local", "mock"],
                           help="Embedding provider (default: mock)")
    args = arg_parser.parse_args()

    # Handle --all flag
    if args.all:
        args.embeddings = True
        args.graph = True

    print("=" * 70)
    print("AI FRAMEWORK BUILDER - COMPLETE BUILD")
    print("=" * 70)
    print()

    # Configuration
    source_dir = Path(".")
    output_dir = Path("ai-ready")
    exclude = ["README.md", "CHANGELOG.md", "GLOSSARY.md", "QUICKSTART.md"]

    # Initialize components
    md_parser = MarkdownParser()
    json_t = JSONTransformer()
    yaml_t = YAMLTransformer()
    jsonld_t = JSONLDTransformer()

    # Find markdown files
    md_files = [f for f in source_dir.glob("*.md") if f.name not in exclude]
    print(f"Found {len(md_files)} markdown files")
    print()

    # =========================================================================
    # PHASE 1: Parse and Transform
    # =========================================================================
    print("-" * 70)
    print("PHASE 1: Parse and Transform to JSON/YAML/JSON-LD")
    print("-" * 70)

    guides = []
    for md_file in md_files:
        doc = md_parser.parse_file(md_file)
        guide = json_t.transform(doc)
        guides.append(guide.model_dump())

        # Save all formats
        guide_id = guide.metadata.id
        json_t.save(doc, output_dir / "json" / "guides" / f"{guide_id}.json")
        yaml_t.save(doc, output_dir / "yaml" / "guides" / f"{guide_id}.yaml")
        jsonld_t.save(doc, output_dir / "jsonld" / "guides" / f"{guide_id}.jsonld")

        print(f"  {md_file.name}: {guide.metadata.word_count} words, {len(guide.content.code_examples)} code examples")

    # Generate collections
    generate_code_collection(
        [json_t.transform(md_parser.parse_file(f)) for f in md_files],
        output_dir / "json" / "collections" / "all-code-examples.json"
    )
    generate_index(
        [json_t.transform(md_parser.parse_file(f)) for f in md_files],
        output_dir / "json" / "index.json"
    )

    total_words = sum(g["metadata"]["word_count"] for g in guides)
    total_code = sum(len(g["content"]["code_examples"]) for g in guides)
    print()
    print(f"Phase 1 complete: {len(guides)} guides, {total_words:,} words, {total_code} code examples")
    print()

    # =========================================================================
    # PHASE 2: Link Graph, Entities, Chunks, Search
    # =========================================================================
    print("-" * 70)
    print("PHASE 2: Link Graph, Entities, Chunks, Search Index")
    print("-" * 70)

    # Build link graph
    print("Building link graph...")
    resolver = LinkResolver()
    for guide in guides:
        resolver.add_guide(guide)
    link_graph = resolver.resolve_all()

    link_graph_path = output_dir / "graph" / "link-graph.json"
    link_graph_path.parent.mkdir(parents=True, exist_ok=True)
    link_graph_path.write_text(
        json.dumps(link_graph.model_dump(), indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"  Links: {link_graph.statistics.get('total_links', 0)}")
    print(f"  Cross-references: {link_graph.statistics.get('cross_references', 0)}")

    # Extract entities
    print("Extracting entities...")
    extractor = EntityExtractor()
    entity_index = extractor.build_entity_index(guides)

    entity_path = output_dir / "graph" / "entities.json"
    entity_path.write_text(
        json.dumps(entity_index, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"  Entities: {entity_index['statistics']['total_entities']}")

    # Cluster by topic
    print("Clustering by topic...")
    clusterer = TopicClusterer()
    clusters = clusterer.cluster_guides(guides)

    clusters_path = output_dir / "graph" / "topic-clusters.json"
    clusters_path.write_text(
        json.dumps({"clusters": clusters}, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"  Clusters: {len(clusters)}")

    # Generate semantic chunks
    print("Generating semantic chunks...")
    config = ChunkingConfig(target_size=400, max_size=800, min_size=100)
    chunker = SemanticChunker(config)

    all_chunks = []
    for guide in guides:
        chunks = chunker.chunk_guide(guide)
        all_chunks.extend(chunks)

    chunks_path = output_dir / "embeddings" / "chunks.json"
    chunks_path.parent.mkdir(parents=True, exist_ok=True)
    chunks_data = {
        "metadata": {
            "total_chunks": len(all_chunks),
            "total_tokens": sum(c.token_estimate for c in all_chunks),
            "generated_at": datetime.now().isoformat(),
        },
        "chunks": [c.model_dump() for c in all_chunks],
    }
    chunks_path.write_text(
        json.dumps(chunks_data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"  Chunks: {len(all_chunks)} ({chunks_data['metadata']['total_tokens']:,} tokens)")

    # Build search index
    print("Building search index...")
    builder = SearchIndexBuilder()
    for guide in guides:
        builder.add_guide(guide)
    search_index = builder.build()

    search_path = output_dir / "search" / "bm25-index.json"
    search_path.parent.mkdir(parents=True, exist_ok=True)
    search_index.save(str(search_path))
    print(f"  Indexed: {search_index._total_docs} documents, {len(search_index._inverted_index)} terms")

    # =========================================================================
    # PHASE 3: Vector Embeddings (Optional)
    # =========================================================================
    if args.embeddings:
        print()
        print("-" * 70)
        print("PHASE 3: Vector Embeddings Index")
        print("-" * 70)
        build_embeddings(chunks_data, output_dir, args.provider)

    # =========================================================================
    # PHASE 4: Knowledge Graph (Optional)
    # =========================================================================
    if args.graph:
        print()
        print("-" * 70)
        print("PHASE 4: Knowledge Graph")
        print("-" * 70)
        build_knowledge_graph_phase(guides, output_dir)

    # =========================================================================
    # Summary
    # =========================================================================
    print()
    print("=" * 70)
    print("BUILD COMPLETE")
    print("=" * 70)
    print()
    print("Generated outputs:")
    print(f"  ai-ready/json/guides/        - {len(guides)} files")
    print(f"  ai-ready/yaml/guides/        - {len(guides)} files")
    print(f"  ai-ready/jsonld/guides/      - {len(guides)} files")
    print(f"  ai-ready/graph/link-graph.json")
    print(f"  ai-ready/graph/entities.json")
    print(f"  ai-ready/graph/topic-clusters.json")
    print(f"  ai-ready/embeddings/chunks.json")
    print(f"  ai-ready/search/bm25-index.json")
    if args.embeddings:
        print(f"  ai-ready/embeddings/vector-index.faiss")
    if args.graph:
        print(f"  ai-ready/graph/knowledge-graph.json")
    print()
    print("Use the CLI to search and query:")
    print("  python -m build.cli search 'your query'")
    print("  python -m build.cli query <guide-id>")
    print("  python -m build.cli entities --type technology")
    print("  python -m build.cli rag-search 'your query'")
    print("  python -m build.cli rag-prompt 'your query'")
    if args.graph:
        print("  python -m build.cli graph-query 'your query'")
        print("  python -m build.cli graph-related <guide-id>")


if __name__ == "__main__":
    main()
