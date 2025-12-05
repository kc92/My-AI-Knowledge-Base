"""
CLI for AI Framework Builder.

Usage:
    ai-build build [--source=DIR] [--output=DIR] [--format=FORMAT]
    ai-build watch [--source=DIR] [--output=DIR]
    ai-build validate [--output=DIR]
    ai-build stats [--source=DIR]
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import click
import yaml
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from build.src.parser import MarkdownParser, ParsedDocument, chunk_document
from build.src.transformer import (
    JSONLDTransformer,
    JSONTransformer,
    TransformedGuide,
    YAMLTransformer,
    generate_code_collection,
    generate_index,
)
from build.src.validator import SchemaValidator, run_full_validation
from build.src.metadata_enricher import FrontmatterEnricher, enrich_directory
from build.src.index_builder import IndexBuilder
from build.src.meta_tools.project_analyzer import ProjectAnalyzer
from build.src.meta_tools.best_practices_checker import BestPracticesChecker, CheckStatus
from build.src.meta_tools.pattern_matcher import PatternMatcher

console = Console()


# =============================================================================
# Configuration
# =============================================================================


def load_config(config_path: Path | None = None) -> dict[str, Any]:
    """Load build configuration."""
    if config_path is None:
        config_path = Path("build/config/build.yaml")

    if config_path.exists():
        return yaml.safe_load(config_path.read_text(encoding="utf-8"))

    # Default config
    return {
        "source": {"directory": ".", "patterns": ["*.md"]},
        "output": {"directory": "ai-ready"},
        "formats": {
            "json": {"enabled": True},
            "yaml": {"enabled": True},
            "jsonld": {"enabled": True},
        },
    }


# =============================================================================
# Build Command
# =============================================================================


@click.group()
@click.version_option(version="1.0.0")
def cli() -> None:
    """AI Framework Builder - Transform documentation to AI-readable formats."""
    pass


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default=".",
    help="Source directory containing markdown files",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="ai-ready",
    help="Output directory for generated files",
)
@click.option(
    "--format",
    "-f",
    "formats",
    multiple=True,
    type=click.Choice(["json", "yaml", "jsonld", "all"]),
    default=["all"],
    help="Output formats to generate",
)
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    help="Path to build configuration file",
)
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def build(
    source: str,
    output: str,
    formats: tuple[str, ...],
    config: str | None,
    verbose: bool,
) -> None:
    """Build AI-readable outputs from markdown documentation."""
    source_path = Path(source)
    output_path = Path(output)

    # Load config
    config_path = Path(config) if config else None
    build_config = load_config(config_path)

    # Determine formats
    if "all" in formats:
        enabled_formats = ["json", "yaml", "jsonld"]
    else:
        enabled_formats = list(formats)

    console.print(f"\n[bold blue]AI Framework Builder[/bold blue]")
    console.print(f"Source: {source_path.absolute()}")
    console.print(f"Output: {output_path.absolute()}")
    console.print(f"Formats: {', '.join(enabled_formats)}\n")

    # Find markdown files
    exclude_patterns = build_config.get("source", {}).get("exclude", [])
    md_files = find_markdown_files(source_path, exclude_patterns)

    if not md_files:
        console.print("[yellow]No markdown files found![/yellow]")
        return

    console.print(f"Found {len(md_files)} markdown files\n")

    # Initialize components
    parser = MarkdownParser()
    json_transformer = JSONTransformer()
    yaml_transformer = YAMLTransformer()
    jsonld_transformer = JSONLDTransformer()

    # Process files
    transformed_guides: list[TransformedGuide] = []
    start_time = time.time()

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Processing...", total=len(md_files))

        for md_file in md_files:
            progress.update(task, description=f"Processing {md_file.name}...")

            try:
                # Parse
                doc = parser.parse_file(md_file)

                # Transform
                guide = json_transformer.transform(doc)
                transformed_guides.append(guide)

                # Save outputs
                guide_id = guide.metadata.id

                if "json" in enabled_formats:
                    json_path = output_path / "json" / "guides" / f"{guide_id}.json"
                    json_transformer.save(doc, json_path)

                if "yaml" in enabled_formats:
                    yaml_path = output_path / "yaml" / "guides" / f"{guide_id}.yaml"
                    yaml_transformer.save(doc, yaml_path)

                if "jsonld" in enabled_formats:
                    jsonld_path = output_path / "jsonld" / "guides" / f"{guide_id}.jsonld"
                    jsonld_transformer.save(doc, jsonld_path)

                if verbose:
                    console.print(f"  [green]✓[/green] {md_file.name} ({guide.metadata.word_count} words)")

            except Exception as e:
                console.print(f"  [red]✗[/red] {md_file.name}: {e}")

            progress.advance(task)

    # Generate collections and index
    console.print("\nGenerating collections...")

    if "json" in enabled_formats:
        generate_code_collection(
            transformed_guides,
            output_path / "json" / "collections" / "all-code-examples.json",
        )
        generate_index(
            transformed_guides,
            output_path / "json" / "index.json",
        )

    if "yaml" in enabled_formats:
        # Generate YAML index
        index_data = {
            "metadata": {
                "version": "1.0.0",
                "generated_at": datetime.now().isoformat(),
                "guide_count": len(transformed_guides),
            },
            "guides": [
                {
                    "id": g.metadata.id,
                    "title": g.metadata.title,
                    "category": g.metadata.category,
                }
                for g in transformed_guides
            ],
        }
        yaml_index_path = output_path / "yaml" / "index.yaml"
        yaml_index_path.parent.mkdir(parents=True, exist_ok=True)
        yaml_index_path.write_text(
            yaml.dump(index_data, default_flow_style=False, allow_unicode=True),
            encoding="utf-8",
        )

    elapsed = time.time() - start_time

    # Print summary
    console.print("\n[bold green]Build complete![/bold green]")
    print_build_summary(transformed_guides, elapsed, enabled_formats)


def find_markdown_files(
    source_dir: Path,
    exclude_patterns: list[str],
) -> list[Path]:
    """Find all markdown files in source directory."""
    md_files: list[Path] = []

    for md_file in source_dir.glob("*.md"):
        # Check exclusions
        if md_file.name in exclude_patterns:
            continue
        md_files.append(md_file)

    return sorted(md_files)


def print_build_summary(
    guides: list[TransformedGuide],
    elapsed: float,
    formats: list[str],
) -> None:
    """Print build summary table."""
    table = Table(title="Build Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Guides Processed", str(len(guides)))
    table.add_row("Total Words", f"{sum(g.metadata.word_count for g in guides):,}")
    table.add_row("Code Examples", str(sum(len(g.content.code_examples) for g in guides)))
    table.add_row("Sections", str(sum(len(g.structure.sections) for g in guides)))
    table.add_row("Chunks Generated", str(sum(len(g.chunks) for g in guides)))
    table.add_row("Output Formats", ", ".join(formats))
    table.add_row("Build Time", f"{elapsed:.2f}s")

    console.print(table)


# =============================================================================
# Stats Command
# =============================================================================


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default=".",
    help="Source directory containing markdown files",
)
def stats(source: str) -> None:
    """Show statistics about the documentation."""
    source_path = Path(source)
    parser = MarkdownParser()
    json_transformer = JSONTransformer()

    md_files = list(source_path.glob("*.md"))

    if not md_files:
        console.print("[yellow]No markdown files found![/yellow]")
        return

    console.print(f"\n[bold blue]Documentation Statistics[/bold blue]\n")

    total_words = 0
    total_code = 0
    total_tables = 0
    total_links = 0
    languages: dict[str, int] = {}
    categories: dict[str, int] = {}

    for md_file in md_files:
        try:
            doc = parser.parse_file(md_file)
            guide = json_transformer.transform(doc)

            total_words += guide.metadata.word_count
            total_code += len(guide.content.code_examples)
            total_tables += len(guide.content.comparison_tables)
            total_links += len(guide.content.internal_links) + len(guide.content.external_references)

            # Count languages
            for code in guide.content.code_examples:
                lang = code.get("language", "unknown")
                languages[lang] = languages.get(lang, 0) + 1

            # Count categories
            cat = guide.metadata.category
            categories[cat] = categories.get(cat, 0) + 1

        except Exception as e:
            console.print(f"[red]Error processing {md_file.name}: {e}[/red]")

    # Print summary
    table = Table(title="Documentation Overview")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Total Guides", str(len(md_files)))
    table.add_row("Total Words", f"{total_words:,}")
    table.add_row("Code Examples", str(total_code))
    table.add_row("Tables", str(total_tables))
    table.add_row("Links", str(total_links))
    table.add_row("Avg Words/Guide", f"{total_words // len(md_files):,}")

    console.print(table)

    # Language breakdown
    if languages:
        lang_table = Table(title="Code Languages")
        lang_table.add_column("Language", style="cyan")
        lang_table.add_column("Count", style="green")

        for lang, count in sorted(languages.items(), key=lambda x: -x[1]):
            lang_table.add_row(lang, str(count))

        console.print(lang_table)

    # Category breakdown
    if categories:
        cat_table = Table(title="Categories")
        cat_table.add_column("Category", style="cyan")
        cat_table.add_column("Count", style="green")

        for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
            cat_table.add_row(cat, str(count))

        console.print(cat_table)


# =============================================================================
# Validate Command
# =============================================================================


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory to validate",
)
@click.option(
    "--schemas",
    type=click.Path(exists=True, file_okay=False),
    default="build/schemas",
    help="Directory containing JSON schemas",
)
def validate(output: str, schemas: str) -> None:
    """Validate generated outputs against schemas."""
    output_path = Path(output)
    schemas_path = Path(schemas)

    console.print(f"\n[bold blue]Validating outputs[/bold blue]\n")

    # Find all generated JSON files
    json_dir = output_path / "json" / "guides"
    if not json_dir.exists():
        console.print(f"[yellow]No JSON output found at {json_dir}[/yellow]")
        return

    json_files = list(json_dir.glob("*.json"))
    console.print(f"Found {len(json_files)} files to validate\n")

    # Load guides
    guides: list[dict[str, Any]] = []
    for json_file in json_files:
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            guides.append(data)
        except json.JSONDecodeError as e:
            console.print(f"[red]Invalid JSON in {json_file.name}: {e}[/red]")

    # Run validation
    result = run_full_validation(
        guides,
        schemas_dir=schemas_path,
        guides_dir=output_path.parent,
    )

    # Print results
    if result.is_valid:
        console.print("[bold green]All validations passed![/bold green]")
    else:
        console.print(f"[bold red]Validation failed with {len(result.errors)} errors[/bold red]")

    if result.warnings:
        console.print(f"[yellow]Warnings: {len(result.warnings)}[/yellow]")

    # Print issues
    for issue in result.issues:
        if issue.level == "error":
            console.print(f"  [red]ERROR[/red] {issue.message}")
            if issue.path:
                console.print(f"         Path: {issue.path}")
        elif issue.level == "warning":
            console.print(f"  [yellow]WARN[/yellow] {issue.message}")

    console.print(f"\nChecked {result.checked_rules} rules, {result.passed_rules} passed")


# =============================================================================
# Watch Command
# =============================================================================


@cli.command()
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default=".",
    help="Source directory to watch",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="ai-ready",
    help="Output directory",
)
def watch(source: str, output: str) -> None:
    """Watch for changes and rebuild automatically."""
    try:
        from watchdog.events import FileSystemEventHandler
        from watchdog.observers import Observer
    except ImportError:
        console.print("[red]watchdog package required for watch mode[/red]")
        console.print("Install with: pip install watchdog")
        return

    source_path = Path(source)
    output_path = Path(output)

    console.print(f"\n[bold blue]Watching for changes[/bold blue]")
    console.print(f"Source: {source_path.absolute()}")
    console.print(f"Press Ctrl+C to stop\n")

    class MarkdownHandler(FileSystemEventHandler):
        def __init__(self) -> None:
            self.parser = MarkdownParser()
            self.json_transformer = JSONTransformer()
            self.yaml_transformer = YAMLTransformer()
            self.jsonld_transformer = JSONLDTransformer()
            self.last_build: dict[str, float] = {}
            self.debounce = 0.5

        def on_modified(self, event: Any) -> None:
            if event.is_directory:
                return
            if not event.src_path.endswith(".md"):
                return

            # Debounce
            now = time.time()
            if event.src_path in self.last_build:
                if now - self.last_build[event.src_path] < self.debounce:
                    return
            self.last_build[event.src_path] = now

            file_path = Path(event.src_path)
            console.print(f"\n[cyan]Change detected:[/cyan] {file_path.name}")

            try:
                doc = self.parser.parse_file(file_path)
                guide = self.json_transformer.transform(doc)
                guide_id = guide.metadata.id

                # Rebuild
                self.json_transformer.save(
                    doc,
                    output_path / "json" / "guides" / f"{guide_id}.json",
                )
                self.yaml_transformer.save(
                    doc,
                    output_path / "yaml" / "guides" / f"{guide_id}.yaml",
                )
                self.jsonld_transformer.save(
                    doc,
                    output_path / "jsonld" / "guides" / f"{guide_id}.jsonld",
                )

                console.print(f"[green]Rebuilt {guide_id}[/green]")

            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")

    handler = MarkdownHandler()
    observer = Observer()
    observer.schedule(handler, str(source_path), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        console.print("\n[yellow]Stopped watching[/yellow]")

    observer.join()


# =============================================================================
# Search Command
# =============================================================================


@cli.command()
@click.argument("query")
@click.option(
    "--index",
    "-i",
    type=click.Path(exists=True),
    default="ai-ready/search/bm25-index.json",
    help="Path to search index",
)
@click.option("--limit", "-l", type=int, default=10, help="Maximum results")
@click.option("--category", "-c", type=str, help="Filter by category")
@click.option("--difficulty", "-d", type=str, help="Filter by difficulty")
def search(
    query: str,
    index: str,
    limit: int,
    category: str | None,
    difficulty: str | None,
) -> None:
    """Search the documentation knowledge base."""
    from build.src.search import BM25Index

    index_path = Path(index)
    if not index_path.exists():
        console.print(f"[red]Search index not found at {index_path}[/red]")
        console.print("Run 'python build_phase2.py' to build the index")
        return

    # Load index
    search_index = BM25Index.load(str(index_path))

    # Build filters
    filters: dict[str, Any] = {}
    if category:
        filters["category"] = category
    if difficulty:
        filters["difficulty"] = difficulty

    # Search
    results = search_index.search(query, filters=filters, limit=limit)

    console.print(f"\n[bold blue]Search Results for:[/bold blue] {query}")
    console.print(f"Found {results.total_results} results in {results.took_ms:.1f}ms\n")

    if not results.results:
        console.print("[yellow]No results found.[/yellow]")
        return

    # Display results
    for i, result in enumerate(results.results, 1):
        console.print(f"[bold cyan]{i}. {result.title}[/bold cyan]")
        console.print(f"   Guide: {result.guide_id}")
        console.print(f"   Score: {result.score:.2f}")
        if result.content_preview:
            preview = result.content_preview[:150] + "..." if len(result.content_preview) > 150 else result.content_preview
            console.print(f"   [dim]{preview}[/dim]")
        console.print()


# =============================================================================
# Query Command
# =============================================================================


@cli.command()
@click.argument("guide_id")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option("--format", "-f", type=click.Choice(["json", "yaml"]), default="json")
def query(guide_id: str, output: str, format: str) -> None:
    """Query a specific guide's data."""
    output_path = Path(output)

    if format == "json":
        guide_path = output_path / "json" / "guides" / f"{guide_id}.json"
    else:
        guide_path = output_path / "yaml" / "guides" / f"{guide_id}.yaml"

    if not guide_path.exists():
        console.print(f"[red]Guide not found: {guide_id}[/red]")

        # Suggest similar guides
        guides_dir = output_path / format / "guides"
        if guides_dir.exists():
            available = [f.stem for f in guides_dir.glob(f"*.{format}")]
            matches = [g for g in available if guide_id.lower() in g.lower()]
            if matches:
                console.print("\nDid you mean:")
                for m in matches[:5]:
                    console.print(f"  - {m}")
        return

    # Load and display guide
    data = json.loads(guide_path.read_text(encoding="utf-8"))

    console.print(f"\n[bold blue]{data['metadata']['title']}[/bold blue]")
    console.print(f"ID: {data['metadata']['id']}")
    console.print(f"Category: {data['metadata'].get('category', 'N/A')}")
    console.print(f"Difficulty: {data['metadata'].get('difficulty', 'N/A')}")
    console.print(f"Words: {data['metadata'].get('word_count', 0):,}")
    console.print(f"Sections: {len(data.get('structure', {}).get('sections', []))}")
    console.print(f"Code Examples: {len(data.get('content', {}).get('code_examples', []))}")
    console.print(f"Tags: {', '.join(data['metadata'].get('tags', []))}")


# =============================================================================
# Related Command
# =============================================================================


@cli.command()
@click.argument("guide_id")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
def related(guide_id: str, output: str) -> None:
    """Find guides related to a specific guide."""
    output_path = Path(output)

    # Load link graph
    graph_path = output_path / "graph" / "link-graph.json"
    if not graph_path.exists():
        console.print("[red]Link graph not found. Run build_phase2.py first.[/red]")
        return

    graph_data = json.loads(graph_path.read_text(encoding="utf-8"))

    # Find the guide node
    nodes = graph_data.get("nodes", {})
    if guide_id not in nodes:
        console.print(f"[red]Guide not found: {guide_id}[/red]")
        return

    node = nodes[guide_id]
    console.print(f"\n[bold blue]Related to: {node['title']}[/bold blue]\n")

    # Outgoing links (this guide references)
    if node.get("outgoing_links"):
        console.print("[cyan]References:[/cyan]")
        for target in node["outgoing_links"]:
            target_title = nodes.get(target, {}).get("title", target)
            console.print(f"  -> {target_title}")
        console.print()

    # Incoming links (referenced by)
    if node.get("incoming_links"):
        console.print("[cyan]Referenced by:[/cyan]")
        for source in node["incoming_links"]:
            source_title = nodes.get(source, {}).get("title", source)
            console.print(f"  <- {source_title}")


# =============================================================================
# Entities Command
# =============================================================================


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option("--type", "-t", "entity_type", type=str, help="Filter by entity type")
@click.option("--limit", "-l", type=int, default=20, help="Maximum results")
def entities(output: str, entity_type: str | None, limit: int) -> None:
    """List extracted entities (technologies, concepts, patterns)."""
    output_path = Path(output)

    # Load entities
    entities_path = output_path / "graph" / "entities.json"
    if not entities_path.exists():
        console.print("[red]Entities not found. Run build_phase2.py first.[/red]")
        return

    data = json.loads(entities_path.read_text(encoding="utf-8"))

    # Filter by type if specified
    if entity_type:
        entity_list = data.get("by_type", {}).get(entity_type, [])
        console.print(f"\n[bold blue]{entity_type.title()} Entities[/bold blue]\n")
    else:
        entity_list = data.get("entities", [])
        console.print("\n[bold blue]All Entities[/bold blue]\n")

    if not entity_list:
        console.print("[yellow]No entities found.[/yellow]")
        return

    # Display entities
    table = Table()
    table.add_column("Name", style="cyan")
    table.add_column("Type", style="green")
    table.add_column("Mentions", style="yellow")
    table.add_column("Guides")

    for entity in entity_list[:limit]:
        table.add_row(
            entity["name"],
            entity.get("type", ""),
            str(entity.get("total_mentions", 0)),
            str(len(entity.get("guides", []))),
        )

    console.print(table)
    console.print(f"\nShowing {min(limit, len(entity_list))} of {len(entity_list)} entities")


# =============================================================================
# RAG Commands
# =============================================================================


@cli.command("build-embeddings")
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option(
    "--provider",
    "-p",
    type=click.Choice(["openai", "local", "mock"]),
    default="mock",
    help="Embedding provider (mock for testing)",
)
@click.option("--model", "-m", type=str, help="Model name for embeddings")
def build_embeddings(output: str, provider: str, model: str | None) -> None:
    """Build vector embeddings index from chunks."""
    try:
        from build.src.embeddings import (
            EmbeddingIndexBuilder,
            get_embedding_provider,
        )
    except ImportError:
        console.print("[red]Embedding dependencies not installed.[/red]")
        console.print("Install with: pip install numpy faiss-cpu")
        console.print("For local models: pip install sentence-transformers")
        console.print("For OpenAI: pip install openai")
        return

    output_path = Path(output)
    chunks_path = output_path / "embeddings" / "chunks.json"

    if not chunks_path.exists():
        console.print(f"[red]Chunks file not found at {chunks_path}[/red]")
        console.print("Run 'python -m build.build_all' first to generate chunks.")
        return

    console.print(f"\n[bold blue]Building Vector Embeddings[/bold blue]\n")

    # Load chunks
    chunks_data = json.loads(chunks_path.read_text(encoding="utf-8"))
    chunks = chunks_data.get("chunks", [])
    console.print(f"Loaded {len(chunks)} chunks")

    # Get embedding provider
    provider_kwargs = {}
    if model:
        provider_kwargs["model"] = model

    try:
        embedding_provider = get_embedding_provider(provider, **provider_kwargs)
        console.print(f"Using {provider} provider: {embedding_provider.model_name}")
        console.print(f"Embedding dimension: {embedding_provider.dimension}")
    except Exception as e:
        console.print(f"[red]Failed to initialize embedding provider: {e}[/red]")
        return

    # Build index
    cache_dir = output_path / "embeddings" / "cache"
    builder = EmbeddingIndexBuilder(embedding_provider, cache_dir)

    console.print("\nGenerating embeddings...")
    start_time = time.time()

    try:
        vector_index = builder.build_from_chunks(chunks)
    except Exception as e:
        console.print(f"[red]Failed to build embeddings: {e}[/red]")
        return

    elapsed = time.time() - start_time

    # Save index
    index_path = output_path / "embeddings" / "vector-index"
    vector_index.save(str(index_path))

    console.print(f"\n[bold green]Embeddings built successfully![/bold green]")
    console.print(f"  Documents indexed: {vector_index.size}")
    console.print(f"  Dimension: {vector_index.dimension}")
    console.print(f"  Time: {elapsed:.2f}s")
    console.print(f"  Saved to: {index_path}.faiss")


@cli.command("rag-search")
@click.argument("query")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option(
    "--method",
    "-m",
    type=click.Choice(["vector", "keyword", "hybrid"]),
    default="keyword",
    help="Search method",
)
@click.option("--limit", "-l", type=int, default=5, help="Maximum results")
@click.option(
    "--provider",
    "-p",
    type=click.Choice(["openai", "local", "mock"]),
    default="mock",
    help="Embedding provider for vector/hybrid search",
)
def rag_search(
    query: str,
    output: str,
    method: str,
    limit: int,
    provider: str,
) -> None:
    """Perform RAG-style retrieval search."""
    try:
        from build.src.retriever import (
            RAGRetriever,
            RetrieverConfig,
            ContextConfig,
        )
        from build.src.embeddings import VectorIndex, get_embedding_provider
    except ImportError:
        console.print("[red]RAG dependencies not installed.[/red]")
        console.print("Install with: pip install numpy faiss-cpu")
        return

    from build.src.search import BM25Index

    output_path = Path(output)

    # Load BM25 index
    bm25_path = output_path / "search" / "bm25-index.json"
    bm25_index = None
    if bm25_path.exists():
        bm25_index = BM25Index.load(str(bm25_path))

    # Load vector index if available
    vector_index = None
    vector_index_path = output_path / "embeddings" / "vector-index"
    if vector_index_path.with_suffix(".json").exists():
        try:
            vector_index = VectorIndex.load(str(vector_index_path))
        except Exception:
            pass

    # Get embedding provider for vector/hybrid search
    embedding_provider = None
    if method in ("vector", "hybrid"):
        if not vector_index:
            console.print("[yellow]Vector index not found. Using keyword search.[/yellow]")
            method = "keyword"
        else:
            try:
                embedding_provider = get_embedding_provider(provider)
            except Exception as e:
                console.print(f"[yellow]Could not load embedding provider: {e}[/yellow]")
                method = "keyword"

    # Create retriever
    config = RetrieverConfig(
        top_k=limit,
        search_method=method,  # type: ignore
        context_config=ContextConfig(max_tokens=2000),
    )

    retriever = RAGRetriever(
        vector_index=vector_index,
        bm25_index=bm25_index,
        embedding_provider=embedding_provider,
        config=config,
    )

    # Perform search
    console.print(f"\n[bold blue]RAG Search:[/bold blue] {query}")
    console.print(f"Method: {method}\n")

    result = retriever.retrieve(query)

    console.print(f"Found {len(result.contexts)} results in {result.took_ms:.1f}ms")
    console.print(f"Method used: {result.retrieval_method}\n")

    if not result.contexts:
        console.print("[yellow]No results found.[/yellow]")
        return

    # Display results
    for i, ctx in enumerate(result.contexts, 1):
        console.print(f"[bold cyan]{i}. {ctx.section or ctx.source}[/bold cyan]")
        console.print(f"   Source: {ctx.source}")
        console.print(f"   Score: {ctx.relevance_score:.4f}")
        preview = ctx.content[:200] + "..." if len(ctx.content) > 200 else ctx.content
        console.print(f"   [dim]{preview}[/dim]")
        console.print()


@cli.command("build-graph")
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="ai-ready",
    help="Output directory",
)
def build_graph(output: str) -> None:
    """Build knowledge graph from guides."""
    from build.src.graph import KnowledgeGraphBuilder, save_graph

    output_path = Path(output)
    json_guides_dir = output_path / "json" / "guides"

    if not json_guides_dir.exists():
        console.print(f"[red]Guides not found at {json_guides_dir}[/red]")
        console.print("Run 'python -m build.build_all' first.")
        return

    console.print(f"\n[bold blue]Building Knowledge Graph[/bold blue]\n")

    # Load guides
    guides: list[dict[str, Any]] = []
    for json_file in json_guides_dir.glob("*.json"):
        data = json.loads(json_file.read_text(encoding="utf-8"))
        guides.append(data)

    console.print(f"Loaded {len(guides)} guides")

    # Build graph
    builder = KnowledgeGraphBuilder()
    graph = builder.build_from_guides(guides)

    # Save graph
    graph_path = output_path / "graph" / "knowledge-graph.json"
    save_graph(graph, graph_path)

    console.print(f"\n[bold green]Knowledge graph built![/bold green]")
    console.print(f"  Nodes: {len(graph.nodes)}")
    console.print(f"  Edges: {len(graph.edges)}")

    # Print node type breakdown
    node_types = graph.metadata.get("node_types", {})
    console.print("\n  Node types:")
    for ntype, count in sorted(node_types.items(), key=lambda x: -x[1]):
        console.print(f"    {ntype}: {count}")

    console.print(f"\n  Saved to: {graph_path}")


@cli.command("graph-query")
@click.argument("query")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option("--max-hops", type=int, default=2, help="Maximum reasoning hops")
def graph_query(query: str, output: str, max_hops: int) -> None:
    """Perform multi-hop graph reasoning query."""
    from build.src.graph import load_graph, GraphRetriever

    output_path = Path(output)
    graph_path = output_path / "graph" / "knowledge-graph.json"

    if not graph_path.exists():
        console.print(f"[red]Knowledge graph not found at {graph_path}[/red]")
        console.print("Run 'python -m build.cli build-graph' first.")
        return

    # Load graph
    graph = load_graph(graph_path)
    retriever = GraphRetriever(graph)

    console.print(f"\n[bold blue]Graph Query:[/bold blue] {query}\n")

    # Perform multi-hop query
    result = retriever.multi_hop_query(query, max_hops=max_hops)

    # Display concepts found
    if result["concepts_found"]:
        console.print("[cyan]Concepts found:[/cyan]")
        for concept in result["concepts_found"]:
            console.print(f"  - {concept}")
        console.print()

    # Display reasoning paths
    if result["paths"]:
        console.print("[cyan]Reasoning paths:[/cyan]")
        for path in result["paths"][:5]:
            path_str = " -> ".join(path["path"])
            console.print(f"  {path_str}")
        console.print()

    # Display related guides
    if result["related_guides"]:
        console.print("[cyan]Related guides:[/cyan]")
        for guide in result["related_guides"]:
            console.print(f"  - {guide['title']} ({guide['id']})")
    else:
        console.print("[yellow]No related guides found.[/yellow]")


@cli.command("graph-related")
@click.argument("guide_id")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option("--limit", "-l", type=int, default=5, help="Maximum results")
def graph_related(guide_id: str, output: str, limit: int) -> None:
    """Find guides related to a given guide using the knowledge graph."""
    from build.src.graph import load_graph, GraphRetriever

    output_path = Path(output)
    graph_path = output_path / "graph" / "knowledge-graph.json"

    if not graph_path.exists():
        console.print(f"[red]Knowledge graph not found at {graph_path}[/red]")
        return

    # Load graph
    graph = load_graph(graph_path)
    retriever = GraphRetriever(graph)

    # Check if guide exists
    if guide_id not in graph.nodes:
        console.print(f"[red]Guide not found: {guide_id}[/red]")
        return

    guide_node = graph.nodes[guide_id]
    console.print(f"\n[bold blue]Guides related to:[/bold blue] {guide_node.label}\n")

    # Get related guides
    related = retriever.get_related_guides(guide_id, max_results=limit)

    if not related:
        console.print("[yellow]No related guides found.[/yellow]")
        return

    # Display results
    table = Table()
    table.add_column("Guide", style="cyan")
    table.add_column("Relevance", style="green")

    for rel_id, score in related:
        rel_node = graph.nodes.get(rel_id)
        if rel_node:
            table.add_row(rel_node.label, f"{score:.2f}")

    console.print(table)


@cli.command("rag-prompt")
@click.argument("query")
@click.option(
    "--output",
    "-o",
    type=click.Path(exists=True, file_okay=False),
    default="ai-ready",
    help="Output directory",
)
@click.option("--max-tokens", type=int, default=4000, help="Maximum context tokens")
@click.option(
    "--format",
    "-f",
    type=click.Choice(["markdown", "xml", "json"]),
    default="markdown",
    help="Context format",
)
def rag_prompt(query: str, output: str, max_tokens: int, format: str) -> None:
    """Generate a RAG prompt with retrieved context."""
    try:
        from build.src.retriever import (
            RAGRetriever,
            RetrieverConfig,
            ContextConfig,
        )
    except ImportError:
        console.print("[red]RAG dependencies not installed.[/red]")
        return

    from build.src.search import BM25Index

    output_path = Path(output)

    # Load BM25 index (using keyword search for simplicity)
    bm25_path = output_path / "search" / "bm25-index.json"
    if not bm25_path.exists():
        console.print(f"[red]Search index not found at {bm25_path}[/red]")
        return

    bm25_index = BM25Index.load(str(bm25_path))

    # Create retriever with keyword search
    config = RetrieverConfig(
        top_k=10,
        search_method="keyword",
        context_config=ContextConfig(
            max_tokens=max_tokens,
            format=format,  # type: ignore
        ),
    )

    retriever = RAGRetriever(
        bm25_index=bm25_index,
        config=config,
    )

    # Generate RAG prompt
    rag_prompt_result = retriever.retrieve_and_assemble(query)

    console.print(f"\n[bold blue]Generated RAG Prompt[/bold blue]\n")
    console.print(f"Query: {query}")
    console.print(f"Total tokens: ~{rag_prompt_result.total_tokens}")
    console.print(f"Sources: {len(rag_prompt_result.sources)}")
    console.print()

    console.print("[bold cyan]System Prompt:[/bold cyan]")
    console.print(rag_prompt_result.system_prompt)
    console.print()

    console.print("[bold cyan]Context Block:[/bold cyan]")
    console.print(rag_prompt_result.context_block[:2000])
    if len(rag_prompt_result.context_block) > 2000:
        console.print(f"\n[dim]... ({len(rag_prompt_result.context_block) - 2000} more chars)[/dim]")
    console.print()

    console.print("[bold cyan]Sources:[/bold cyan]")
    for source in rag_prompt_result.sources:
        console.print(f"  - {source}")


# =============================================================================
# Metadata Enrichment Command
# =============================================================================


@cli.command("enrich")
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default="notebooklm-upload",
    help="Source directory containing markdown files",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default=None,
    help="Output directory (default: same as source)",
)
@click.option(
    "--pattern",
    "-p",
    default="*.md",
    help="Glob pattern for markdown files",
)
@click.option("--dry-run", is_flag=True, help="Show what would be done without making changes")
def enrich(source: str, output: str | None, pattern: str, dry_run: bool) -> None:
    """Add YAML frontmatter metadata to markdown documentation."""
    source_path = Path(source)
    output_path = Path(output) if output else source_path

    console.print(f"\n[bold blue]Metadata Enrichment[/bold blue]")
    console.print(f"Source: {source_path.absolute()}")
    console.print(f"Output: {output_path.absolute()}")
    console.print(f"Pattern: {pattern}")
    if dry_run:
        console.print("[yellow]DRY RUN MODE - No files will be modified[/yellow]")
    console.print()

    # Find files
    files = list(source_path.glob(pattern))
    console.print(f"Found {len(files)} markdown files\n")

    if dry_run:
        # Just show what would be processed
        enricher = FrontmatterEnricher()
        for file_path in files:
            try:
                content = file_path.read_text(encoding='utf-8')
                has_frontmatter = content.strip().startswith('---')
                status = "[green]skip (has frontmatter)[/green]" if has_frontmatter else "[yellow]would enrich[/yellow]"
                console.print(f"  {file_path.name}: {status}")
            except Exception as e:
                console.print(f"  {file_path.name}: [red]error: {e}[/red]")
        return

    # Run enrichment
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Enriching files...", total=len(files))

        result = enrich_directory(source_path, output_path, pattern)

        progress.update(task, completed=len(files))

    # Display results
    console.print(f"\n[bold green]Enrichment Complete[/bold green]")
    console.print(f"Total files: {result['total_files']}")
    console.print(f"Enriched: [green]{result['enriched']}[/green]")
    console.print(f"Skipped (already had frontmatter): [yellow]{result['skipped']}[/yellow]")

    if result['errors']:
        console.print(f"\n[red]Errors: {len(result['errors'])}[/red]")
        for error in result['errors']:
            console.print(f"  {error['file']}: {error['error']}")


# =============================================================================
# Index Building Command
# =============================================================================


@cli.command("index-build")
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default="notebooklm-upload",
    help="Source directory containing markdown files",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="ai-ready",
    help="Output directory for registry files",
)
@click.option(
    "--pattern",
    "-p",
    default="*.md",
    help="Glob pattern for markdown files",
)
def index_build(source: str, output: str, pattern: str) -> None:
    """Build concept registry and cross-reference maps."""
    source_path = Path(source)
    output_path = Path(output)

    console.print(f"\n[bold blue]Index Builder[/bold blue]")
    console.print(f"Source: {source_path.absolute()}")
    console.print(f"Output: {output_path.absolute()}")
    console.print(f"Pattern: {pattern}\n")

    # Build indexes
    console.print("[cyan]Building indexes...[/cyan]")

    builder = IndexBuilder()
    result = builder.build_complete_index(source_path, output_path, pattern)

    # Display results
    console.print(f"\n[bold green]Index Building Complete[/bold green]")
    console.print(f"Total documents: {result['total_documents']}")
    console.print(f"Total concepts: [cyan]{result['total_concepts']}[/cyan]")
    console.print(f"Total patterns: [cyan]{result['total_patterns']}[/cyan]")
    console.print(f"Cross-references: [cyan]{result['cross_references']}[/cyan]")
    console.print(f"\n[bold]Output location:[/bold] {result['output_dir']}")

    # List generated files
    registry_dir = Path(result['output_dir'])
    if registry_dir.exists():
        console.print("\n[bold]Generated files:[/bold]")
        for file in registry_dir.glob("*.json"):
            size_kb = file.stat().st_size / 1024
            console.print(f"  - {file.name} ({size_kb:.1f} KB)")


# =============================================================================
# Pattern Template Commands
# =============================================================================


@cli.command("extract-patterns")
@click.option(
    "--source",
    "-s",
    type=click.Path(exists=True, file_okay=False),
    default="notebooklm-upload",
    help="Source directory containing pattern markdown files",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="templates/extracted",
    help="Output directory for extracted templates",
)
@click.option(
    "--patterns",
    "-p",
    multiple=True,
    help="Specific pattern IDs to extract (e.g., 22-prompt-chaining)",
)
def extract_patterns(source: str, output: str, patterns: tuple) -> None:
    """Extract pattern templates from markdown documentation."""
    from build.src.pattern_templates import extract_all_patterns

    source_path = Path(source)
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    console.print(f"\n[bold blue]Pattern Template Extraction[/bold blue]")
    console.print(f"Source: {source_path.absolute()}")
    console.print(f"Output: {output_path.absolute()}\n")

    # Extract patterns
    pattern_ids = list(patterns) if patterns else None
    templates = extract_all_patterns(source_path, output_path, pattern_ids)

    # Display results
    console.print(f"[bold green]Extraction Complete[/bold green]")
    console.print(f"Total patterns extracted: [cyan]{len(templates)}[/cyan]\n")

    # Show extracted patterns
    for pattern_id, template in templates.items():
        console.print(f"  {pattern_id}")
        console.print(f"    Type: {template.pattern_type}")
        console.print(f"    Complexity: {template.complexity}")
        console.print(f"    Portability: {template.portability}")


@cli.command("generate-code")
@click.option(
    "--pattern",
    "-p",
    required=True,
    help="Pattern ID (e.g., 22-prompt-chaining)",
)
@click.option(
    "--framework",
    "-f",
    type=click.Choice(["langchain", "langgraph", "pydantic_ai", "crewai"]),
    default="langchain",
    help="Target framework",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    default="templates/generated",
    help="Output directory for generated code",
)
@click.option(
    "--project-name",
    default="MyProject",
    help="Project name for code generation",
)
def generate_code(pattern: str, framework: str, output: str, project_name: str) -> None:
    """Generate framework-specific code from a pattern template."""
    import json
    from build.src.pattern_templates import PatternTemplate, TemplateGenerator

    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    console.print(f"\n[bold blue]Code Generation[/bold blue]")
    console.print(f"Pattern: {pattern}")
    console.print(f"Framework: {framework}")
    console.print(f"Output: {output_path.absolute()}\n")

    # Load pattern template
    template_file = Path(f"templates/extracted/{pattern}-template.json")
    if not template_file.exists():
        console.print(f"[red]Error: Template not found: {template_file}[/red]")
        console.print("[yellow]Run 'ai-build extract-patterns' first[/yellow]")
        return

    with open(template_file, encoding='utf-8') as f:
        template_data = json.load(f)

    template = PatternTemplate(**template_data)

    # Generate code
    generator = TemplateGenerator()
    context = {"project_name": project_name}

    if framework == "langchain":
        code = generator.generate_langchain_code(template, context)
    elif framework == "langgraph":
        code = generator.generate_langgraph_code(template, context)
    elif framework == "pydantic_ai":
        code = generator.generate_pydantic_ai_code(template, context)
    elif framework == "crewai":
        code = generator.generate_crewai_code(template, context)

    # Save code
    output_file = output_path / f"{pattern}-{framework}.py"
    output_file.write_text(code, encoding='utf-8')

    console.print(f"[bold green]Code Generated[/bold green]")
    console.print(f"Output file: {output_file}\n")

    # Show preview
    console.print("[bold]Preview:[/bold]")
    lines = code.split('\n')[:20]
    for line in lines:
        console.print(line)
    if len(code.split('\n')) > 20:
        console.print("...")


# =============================================================================
# Meta-Tools Commands
# =============================================================================


@cli.command("analyze")
@click.argument("project_path", type=click.Path(exists=True, file_okay=False))
@click.option("--verbose", "-v", is_flag=True, help="Show detailed analysis")
def analyze(project_path: str, verbose: bool) -> None:
    """Analyze an external project for patterns and tech stack."""
    import asyncio

    project = Path(project_path)

    console.print(f"\n[bold blue]Project Analysis[/bold blue]")
    console.print(f"Analyzing: {project.absolute()}\n")

    # Run analysis
    analyzer = ProjectAnalyzer()

    async def run_analysis():
        return await analyzer.analyze_project(project)

    with console.status("[cyan]Analyzing project...", spinner="dots"):
        report = asyncio.run(run_analysis())

    # Display results
    console.print(f"[bold green]Analysis Complete[/bold green]\n")

    # Basic info
    table = Table(title="Project Overview")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Project Path", str(report.project_path))
    table.add_row("Project Type", report.project_type)
    table.add_row("Overall Score", f"{report.overall_score:.1f}/100")
    table.add_row("Total Files", str(report.structure.total_files))
    table.add_row("Python Files", str(report.structure.python_files))
    table.add_row("Has Tests", "Yes" if report.structure.has_tests else "No")
    table.add_row("Has Docker", "Yes" if report.structure.has_dockerfile else "No")
    table.add_row("Has CI/CD", "Yes" if report.structure.has_cicd else "No")

    console.print(table)

    # Tech stack
    console.print(f"\n[bold cyan]Tech Stack[/bold cyan]")
    console.print(f"Languages: {', '.join(report.tech_stack.languages) or 'None detected'}")
    console.print(f"Frameworks: {', '.join(report.tech_stack.frameworks) or 'None detected'}")
    if report.tech_stack.detected_framework:
        console.print(f"Primary Framework: [green]{report.tech_stack.detected_framework}[/green]")

    # Detected patterns
    detected = [p for p in report.detected_patterns if p.detected]
    if detected:
        console.print(f"\n[bold cyan]Detected Patterns ({len(detected)})[/bold cyan]")
        for pattern in detected:
            console.print(f"  [green]+[/green] {pattern.pattern_name} (confidence: {pattern.confidence:.0%})")
            if verbose and pattern.evidence:
                for evidence in pattern.evidence[:3]:
                    console.print(f"      - {evidence}")

    # Missing patterns
    if report.missing_patterns:
        console.print(f"\n[bold yellow]Missing Patterns ({len(report.missing_patterns)})[/bold yellow]")
        for pattern_id in report.missing_patterns[:10]:
            console.print(f"  [yellow]-[/yellow] {pattern_id}")

    # Recommendations
    if report.recommendations:
        console.print(f"\n[bold cyan]Recommendations ({len(report.recommendations)})[/bold cyan]")
        for rec in report.recommendations[:5]:
            priority_color = {
                "critical": "red",
                "high": "yellow",
                "medium": "blue",
                "low": "white"
            }.get(rec["priority"], "white")
            console.print(f"  [{priority_color}]{rec['priority'].upper()}[/{priority_color}]: {rec['title']}")
            if verbose:
                console.print(f"    {rec['description']}")

    console.print(f"\n[dim]Run 'ai-build check {project_path}' for detailed best practices validation[/dim]")


@cli.command("check")
@click.argument("project_path", type=click.Path(exists=True, file_okay=False))
@click.option(
    "--checklists",
    "-c",
    multiple=True,
    help="Specific checklists to run (e.g., security, reliability)",
)
@click.option("--show-passed", is_flag=True, help="Show passed checks")
@click.option("--fix", is_flag=True, help="Show auto-fix commands")
def check(project_path: str, checklists: tuple, show_passed: bool, fix: bool) -> None:
    """Run best practices checks on a project."""
    import asyncio

    project = Path(project_path)
    checklist_names = list(checklists) if checklists else None

    console.print(f"\n[bold blue]Best Practices Check[/bold blue]")
    console.print(f"Project: {project.absolute()}")
    if checklist_names:
        console.print(f"Checklists: {', '.join(checklist_names)}")
    console.print()

    # Run checks
    checker = BestPracticesChecker()

    async def run_checks():
        return await checker.check_project(project, checklist_names)

    with console.status("[cyan]Running checks...", spinner="dots"):
        report = asyncio.run(run_checks())

    # Display summary
    console.print(f"[bold green]Check Complete[/bold green]\n")

    summary_table = Table(title="Summary")
    summary_table.add_column("Metric", style="cyan")
    summary_table.add_column("Count", style="green")

    summary_table.add_row("Total Checks", str(report.total_checks))
    summary_table.add_row("Passed", f"[green]{report.passed}[/green]")
    summary_table.add_row("Failed", f"[red]{report.failed}[/red]")
    summary_table.add_row("Warnings", f"[yellow]{report.warnings}[/yellow]")
    summary_table.add_row("Auto-fixable", f"[blue]{report.auto_fixable_count}[/blue]")

    console.print(summary_table)

    # Severity breakdown
    console.print(f"\n[bold cyan]Issues by Severity[/bold cyan]")
    console.print(f"  [red]Critical:[/red] {report.critical_issues}")
    console.print(f"  [yellow]High:[/yellow] {report.high_issues}")
    console.print(f"  [blue]Medium:[/blue] {report.medium_issues}")
    console.print(f"  [white]Low:[/white] {report.low_issues}")

    # Category breakdown
    if report.summary_by_category:
        console.print(f"\n[bold cyan]Results by Category[/bold cyan]")
        for category, stats in report.summary_by_category.items():
            console.print(
                f"  {category.upper()}: "
                f"[green]{stats['pass']} pass[/green], "
                f"[red]{stats['fail']} fail[/red], "
                f"[yellow]{stats['warning']} warning[/yellow]"
            )

    # Show passed checks if requested
    if show_passed:
        passed_checks = [r for r in report.results if r.status == CheckStatus.PASS]
        if passed_checks:
            console.print(f"\n[bold green]Passed Checks ({len(passed_checks)})[/bold green]")
            for check in passed_checks[:10]:
                console.print(f"  [green]+[/green] {check.check_name}")

    # Show failed checks
    failed_checks = [r for r in report.results if r.status == CheckStatus.FAIL]
    if failed_checks:
        console.print(f"\n[bold red]Failed Checks ({len(failed_checks)})[/bold red]")
        for check in failed_checks[:15]:
            symbol = "[blue][AUTO-FIX][/blue]" if check.auto_fixable else "[white][MANUAL][/white]"
            console.print(f"  {symbol} {check.check_name} ([{check.severity}])")
            console.print(f"    {check.description}")
            if check.fix_suggestion:
                console.print(f"    [dim]Fix: {check.fix_suggestion}[/dim]")

    # Show warnings
    warning_checks = [r for r in report.results if r.status == CheckStatus.WARNING]
    if warning_checks:
        console.print(f"\n[bold yellow]Warnings ({len(warning_checks)})[/bold yellow]")
        for check in warning_checks[:10]:
            console.print(f"  [yellow]![/yellow] {check.check_name}")
            console.print(f"    {check.description}")

    # Show auto-fix commands
    if fix:
        fix_commands = checker.generate_fix_commands(report)
        if fix_commands:
            console.print(f"\n[bold blue]Auto-fix Commands[/bold blue]")
            for cmd in fix_commands:
                console.print(f"  $ {cmd}")
        else:
            console.print(f"\n[dim]No auto-fix commands available[/dim]")

    console.print(f"\n[dim]Run 'ai-build recommend {project_path}' for improvement suggestions[/dim]")


@cli.command("recommend")
@click.argument("project_path", type=click.Path(exists=True, file_okay=False))
@click.option("--max-recommendations", "-n", type=int, default=10, help="Maximum recommendations")
@click.option("--show-steps", is_flag=True, help="Show implementation steps")
def recommend(project_path: str, max_recommendations: int, show_steps: bool) -> None:
    """Get pattern recommendations for improving a project."""
    import asyncio
    import json
    from build.src.pattern_templates import PatternTemplate

    project = Path(project_path)

    console.print(f"\n[bold blue]Pattern Recommendations[/bold blue]")
    console.print(f"Project: {project.absolute()}\n")

    # First analyze the project
    analyzer = ProjectAnalyzer()

    async def run_analysis():
        return await analyzer.analyze_project(project)

    with console.status("[cyan]Analyzing project...", spinner="dots"):
        analysis_report = asyncio.run(run_analysis())

    # Load patterns
    patterns = {}
    template_dir = Path("templates/extracted")

    if template_dir.exists():
        for template_file in template_dir.glob("*-template.json"):
            try:
                with open(template_file, encoding='utf-8') as f:
                    data = json.load(f)
                    pattern = PatternTemplate(**data)
                    patterns[pattern.id] = pattern
            except Exception as e:
                console.print(f"[yellow]Warning: Could not load {template_file.name}: {e}[/yellow]")

    if not patterns:
        console.print("[red]No pattern templates found.[/red]")
        console.print("[yellow]Run 'ai-build extract-patterns' first to extract patterns[/yellow]")
        return

    # Get recommendations
    matcher = PatternMatcher(patterns)
    improvement_report = matcher.recommend_patterns(analysis_report, max_recommendations)

    # Display results
    console.print(f"[bold green]Recommendations Generated[/bold green]\n")

    # Score comparison
    score_table = Table(title="Score Impact")
    score_table.add_column("Metric", style="cyan")
    score_table.add_column("Value", style="green")

    score_table.add_row("Current Score", f"{improvement_report.current_score:.1f}/100")
    score_table.add_row("Potential Score", f"{improvement_report.potential_score:.1f}/100")
    score_improvement = improvement_report.potential_score - improvement_report.current_score
    score_table.add_row("Improvement", f"+{score_improvement:.1f}")
    score_table.add_row("Estimated Effort", improvement_report.estimated_total_effort.upper())

    console.print(score_table)

    # Quick wins
    if improvement_report.quick_wins:
        console.print(f"\n[bold green]Quick Wins ({len(improvement_report.quick_wins)})[/bold green]")
        for rec in improvement_report.quick_wins:
            console.print(f"  [green]>[/green] {rec.pattern_name}")
            console.print(f"    Priority: {rec.priority_score:.2f} | Impact: {rec.impact_score:.0%} | Effort: {rec.effort_score:.0%}")
            if rec.decision_result.reasoning:
                console.print(f"    [dim]{rec.decision_result.reasoning[0]}[/dim]")

    # High impact
    if improvement_report.high_impact:
        console.print(f"\n[bold cyan]High Impact ({len(improvement_report.high_impact)})[/bold cyan]")
        for rec in improvement_report.high_impact:
            console.print(f"  [cyan]*[/cyan] {rec.pattern_name}")
            console.print(f"    Priority: {rec.priority_score:.2f} | Impact: {rec.impact_score:.0%} | Effort: {rec.effort_score:.0%}")

    # Long term
    if improvement_report.long_term:
        console.print(f"\n[bold yellow]Long Term ({len(improvement_report.long_term)})[/bold yellow]")
        for rec in improvement_report.long_term[:5]:
            console.print(f"  [yellow]o[/yellow] {rec.pattern_name}")
            console.print(f"    Priority: {rec.priority_score:.2f} | Impact: {rec.impact_score:.0%} | Effort: {rec.effort_score:.0%}")

    # Implementation plan
    if improvement_report.improvement_plan:
        console.print(f"\n[bold cyan]Implementation Plan[/bold cyan]")
        for plan in improvement_report.improvement_plan[:5]:
            console.print(f"\n  [cyan]#{plan.priority}[/cyan] {plan.pattern_name}")
            console.print(f"    Effort: {plan.estimated_effort.upper()} | Impact: {plan.expected_impact.upper()}")

            if show_steps and plan.implementation_steps:
                console.print(f"    [bold]Steps:[/bold]")
                for step in plan.implementation_steps[:5]:
                    console.print(f"      - {step}")
                if len(plan.implementation_steps) > 5:
                    console.print(f"      [dim]... and {len(plan.implementation_steps) - 5} more steps[/dim]")

    console.print(f"\n[dim]Run 'ai-build implement <pattern-id> {project_path}' to generate implementation code[/dim]")


@cli.command("implement")
@click.argument("pattern_id")
@click.argument("project_path", type=click.Path(exists=True, file_okay=False))
@click.option(
    "--framework",
    "-f",
    type=click.Choice(["langchain", "langgraph", "pydantic_ai", "crewai", "auto"]),
    default="auto",
    help="Target framework (auto detects from project)",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(file_okay=False),
    help="Output directory (default: project root)",
)
@click.option("--dry-run", is_flag=True, help="Show what would be generated without creating files")
def implement(
    pattern_id: str,
    project_path: str,
    framework: str,
    output: str | None,
    dry_run: bool,
) -> None:
    """Generate implementation code for a pattern in a project."""
    import asyncio
    import json
    from build.src.pattern_templates import PatternTemplate, TemplateGenerator

    project = Path(project_path)
    output_path = Path(output) if output else project

    console.print(f"\n[bold blue]Pattern Implementation[/bold blue]")
    console.print(f"Pattern: {pattern_id}")
    console.print(f"Project: {project.absolute()}")
    console.print(f"Output: {output_path.absolute()}")
    if dry_run:
        console.print("[yellow]DRY RUN - No files will be created[/yellow]")
    console.print()

    # Load pattern template
    template_file = Path(f"templates/extracted/{pattern_id}-template.json")
    if not template_file.exists():
        console.print(f"[red]Error: Pattern template not found: {pattern_id}[/red]")
        console.print("[yellow]Run 'ai-build extract-patterns' first[/yellow]")
        return

    with open(template_file, encoding='utf-8') as f:
        template_data = json.load(f)

    pattern = PatternTemplate(**template_data)

    # Auto-detect framework if needed
    if framework == "auto":
        analyzer = ProjectAnalyzer()

        async def detect_framework():
            report = await analyzer.analyze_project(project)
            return report.tech_stack.detected_framework

        with console.status("[cyan]Detecting framework...", spinner="dots"):
            detected = asyncio.run(detect_framework())

        if detected:
            framework = detected.lower()
            console.print(f"[green]Detected framework: {framework}[/green]\n")
        else:
            framework = "langchain"
            console.print(f"[yellow]Could not detect framework, using default: {framework}[/yellow]\n")

    # Generate code
    generator = TemplateGenerator()
    context = {
        "project_name": project.name,
        "project_path": str(project),
    }

    console.print(f"[cyan]Generating {framework} implementation...[/cyan]")

    if framework == "langchain":
        code = generator.generate_langchain_code(pattern, context)
    elif framework == "langgraph":
        code = generator.generate_langgraph_code(pattern, context)
    elif framework == "pydantic_ai":
        code = generator.generate_pydantic_ai_code(pattern, context)
    elif framework == "crewai":
        code = generator.generate_crewai_code(pattern, context)
    else:
        console.print(f"[red]Unknown framework: {framework}[/red]")
        return

    # Show or save
    if dry_run:
        console.print(f"\n[bold]Generated Code Preview:[/bold]")
        console.print(f"[dim]Would be saved to: {output_path / f'{pattern_id}-{framework}.py'}[/dim]\n")
        lines = code.split('\n')[:30]
        for line in lines:
            console.print(line)
        if len(code.split('\n')) > 30:
            console.print("\n[dim]... (truncated)[/dim]")
    else:
        # Save generated code
        output_file = output_path / f"{pattern_id}-{framework}.py"
        output_file.write_text(code, encoding='utf-8')

        console.print(f"\n[bold green]Implementation Generated[/bold green]")
        console.print(f"Output file: {output_file}")
        console.print(f"Lines of code: {len(code.split(chr(10)))}")

        # Show preview
        console.print(f"\n[bold]Preview:[/bold]")
        lines = code.split('\n')[:20]
        for line in lines:
            console.print(line)
        if len(code.split('\n')) > 20:
            console.print("\n[dim]... (see full file for complete implementation)[/dim]")


# =============================================================================
# Main
# =============================================================================


def main() -> None:
    """CLI entry point."""
    cli()


if __name__ == "__main__":
    main()
